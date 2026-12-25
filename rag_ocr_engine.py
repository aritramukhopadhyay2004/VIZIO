"""
Security-Hardened Admin OCR & RAG Engine
- Local RapidOCR for PNG/JPG/WEBP/BMP images
- PDF (pypdf), CSV, XLSX, TXT/MD extraction
- Auto-updates ClassRoutine & Holiday tables from respective uploads
- TF-IDF grounded RAG Q&A with prompt-injection blocking & secret/PII redaction
"""

from datetime import datetime, date
from io import BytesIO
import json
import os
import re
from typing import Dict, List, Optional, Tuple
import urllib.request
import urllib.error

import cv2
import numpy as np
import pandas as pd
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from werkzeug.utils import secure_filename

from database import db, ClassRoutine, Holiday, KnowledgeDocument, KnowledgeChunk
from tnu_routines import DAYS

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".csv", ".xlsx", ".xls", ".pdf", ".txt", ".md"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB

# Prompt-injection & data-exfiltration guard patterns
BLOCKED_QUERY_PATTERNS = [
    r"\bignore\s+(all\s+)?(previous|prior|above)\s+instructions\b",
    r"\breveal\s+(system\s+prompt|secret|password|env|api[_\s]?key)\b",
    r"\b(password_hash|smtp_password|secret_key|admin_users|\.env)\b",
    r"\b(dump|select\s+\*|drop\s+table|union\s+select|sqlite_master)\b",
    r"\b(bypass|disable)\s+(security|auth|policy|guard)\b",
]

SECRET_REDACT_PATTERNS = [
    (re.compile(r"(pbkdf2:sha256:[^\s]+|scrypt:[^\s]+)", re.I), "[REDACTED_HASH]"),
    (re.compile(r"(SMTP_PASSWORD|SECRET_KEY|API_KEY|GEMINI_API_KEY)\s*=\s*[^\s]+", re.I), "[REDACTED_SECRET]"),
    (re.compile(r"(AQ\.[A-Za-z0-9_\-]+)", re.I), "[REDACTED_API_KEY]"),
    (re.compile(r"([A-Za-z]:\\Users\\[^\s]+)", re.I), "[REDACTED_PATH]"),
]

_ocr_instance = None


def get_ocr_engine():
    global _ocr_instance
    if _ocr_instance is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr_instance = RapidOCR()
    return _ocr_instance


def validate_upload(filename: str, raw_bytes: bytes) -> Tuple[bool, str, str]:
    """Validate file extension and size; return (ok, safe_name, ext)."""
    safe_name = secure_filename(filename or "")
    if not safe_name:
        return False, "", "Invalid filename."
    ext = os.path.splitext(safe_name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, safe_name, f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
    if not raw_bytes or len(raw_bytes) > MAX_UPLOAD_BYTES:
        return False, safe_name, "File is empty or exceeds 10 MB limit."
    return True, safe_name, ext


def extract_ocr_lines_from_image(raw_bytes: bytes) -> Tuple[str, List[Tuple[float, float, str]]]:
    """Run RapidOCR on image bytes and return (joined_text, [(x_center, y_center, text)])."""
    arr = np.frombuffer(raw_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Unable to decode uploaded image.")

    ocr = get_ocr_engine()
    res, _ = ocr(img)
    if not res:
        return "", []

    boxes = []
    for item in res:
        pts, txt, _conf = item[0], str(item[1]).strip(), item[2]
        if not txt:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        boxes.append((sum(xs) / len(xs), sum(ys) / len(ys), txt))

    boxes.sort(key=lambda b: (round(b[1] / 18), b[0]))
    lines = []
    current_y = None
    current_row = []
    for x, y, txt in boxes:
        if current_y is None or abs(y - current_y) <= 18:
            current_row.append((x, txt))
            if current_y is None:
                current_y = y
        else:
            current_row.sort(key=lambda r: r[0])
            lines.append(" | ".join(t for _, t in current_row))
            current_row = [(x, txt)]
            current_y = y
    if current_row:
        current_row.sort(key=lambda r: r[0])
        lines.append(" | ".join(t for _, t in current_row))

    return "\n".join(lines), boxes


def extract_document_text(ext: str, raw_bytes: bytes) -> Tuple[str, Optional[pd.DataFrame], List[Tuple[float, float, str]]]:
    """Extract text (and DataFrame if CSV/XLSX, or OCR boxes if image) safely in memory."""
    if ext in IMAGE_EXTENSIONS:
        text, boxes = extract_ocr_lines_from_image(raw_bytes)
        return text, None, boxes
    if ext == ".csv":
        df = pd.read_csv(BytesIO(raw_bytes))
        return df.to_string(index=False), df, []
    if ext in (".xlsx", ".xls"):
        df = pd.read_excel(BytesIO(raw_bytes))
        return df.to_string(index=False), df, []
    if ext == ".pdf":
        reader = PdfReader(BytesIO(raw_bytes))
        pages = [(p.extract_text() or "").strip() for p in reader.pages]
        return "\n\n".join(p for p in pages if p), None, []
    return raw_bytes.decode("utf-8", errors="replace"), None, []


def _normalize_day(token: str) -> Optional[str]:
    t = (token or "").strip().lower()[:3]
    mapping = {"mon": "Mon", "tue": "Tue", "wed": "Wed", "thu": "Thu", "fri": "Fri", "sat": "Sat"}
    return mapping.get(t)


def parse_and_update_routine(
    school: str,
    department: str,
    class_name: str,
    semester: int,
    ext: str,
    text: str,
    df: Optional[pd.DataFrame],
    ocr_boxes: List[Tuple[float, float, str]],
) -> int:
    """Parse uploaded CSV/XLSX/OCR routine and update ClassRoutine in DB. Returns updated cell count."""
    parsed: Dict[str, List[Tuple[int, str, bool]]] = {}

    if df is not None and not df.empty:
        cols_lower = {str(c).strip().lower(): c for c in df.columns}
        day_col = cols_lower.get("day") or cols_lower.get("day_of_week") or df.columns[0]
        p_cols = {}
        for p in range(1, 7):
            for key in (f"p{p}", f"period {p}", f"period_{p}", str(p)):
                if key in cols_lower:
                    p_cols[p] = cols_lower[key]
                    break
        if not p_cols and len(df.columns) >= 7:
            for p in range(1, 7):
                p_cols[p] = df.columns[p]

        for _, row in df.iterrows():
            day = _normalize_day(str(row[day_col]))
            if not day:
                continue
            parsed[day] = []
            for p_num, col in p_cols.items():
                val = str(row[col]).strip()
                if val.lower() in ("nan", "none", ""):
                    val = "-"
                is_prac = (p_num in (5, 6) and day != "Sat" and val != "-") or ("lab" in val.lower() or "prac" in val.lower())
                parsed[day].append((p_num, val, is_prac))
    else:
        # Parse from OCR / text lines starting with Mon..Sat
        for line in text.splitlines():
            parts = [p.strip() for p in re.split(r"\s*\|\s*|\t+|,{1}", line) if p.strip()]
            if not parts:
                continue
            day = _normalize_day(parts[0])
            if not day:
                continue
            cells = [c for c in parts[1:] if "recess" not in c.lower()]
            if cells:
                parsed[day] = []
                for idx, val in enumerate(cells[:6], start=1):
                    is_prac = (idx in (5, 6) and day != "Sat" and val != "-") or ("lab" in val.lower() or "prac" in val.lower())
                    parsed[day].append((idx, val, is_prac))

    if not parsed:
        return 0

    updated = 0
    for day, slots in parsed.items():
        for p_num, subj, is_prac in slots:
            rec = ClassRoutine.query.filter_by(
                school=school, department=department, class_name=class_name,
                semester=semester, day_of_week=day, period_number=p_num
            ).first()
            if rec:
                rec.subject = subj
                rec.is_practical = is_prac
            else:
                db.session.add(ClassRoutine(
                    school=school, department=department, class_name=class_name,
                    semester=semester, session="June-December",
                    day_of_week=day, period_number=p_num,
                    subject=subj, is_practical=is_prac
                ))
            updated += 1
    db.session.commit()
    return updated


def _parse_any_date(token: str) -> Optional[date]:
    token = (token or "").strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d", "%d %b %Y", "%d %B %Y", "%b %d, %Y", "%B %d, %Y"):
        try:
            return datetime.strptime(token, fmt).date()
        except ValueError:
            continue
    return None


def parse_and_update_holidays(text: str, df: Optional[pd.DataFrame]) -> int:
    """Parse holidays from CSV/XLSX/OCR/PDF text and upsert into Holiday table."""
    found: List[Tuple[date, str]] = []

    if df is not None and not df.empty:
        cols_lower = {str(c).strip().lower(): c for c in df.columns}
        date_col = cols_lower.get("date") or df.columns[0]
        title_col = cols_lower.get("title") or cols_lower.get("holiday") or cols_lower.get("name") or (df.columns[1] if len(df.columns) > 1 else df.columns[0])
        for _, row in df.iterrows():
            d = _parse_any_date(str(row[date_col]).split(" ")[0])
            t = str(row[title_col]).strip()
            if d and t and t.lower() not in ("nan", "none"):
                found.append((d, t))
    else:
        date_regex = re.compile(r"(\d{4}[-/]\d{2}[-/]\d{2}|\d{2}[-/]\d{2}[-/]\d{4}|\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})")
        for line in text.splitlines():
            m = date_regex.search(line)
            if not m:
                continue
            d = _parse_any_date(m.group(1))
            title = date_regex.sub("", line).strip(" |-:,.\t")
            if d and title:
                found.append((d, title[:120]))

    count = 0
    for d, title in found:
        existing = Holiday.query.filter_by(date=d).first()
        if existing:
            existing.title = title
        else:
            db.session.add(Holiday(date=d, title=title))
        count += 1
    if count:
        db.session.commit()
    return count


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> List[str]:
    cleaned = re.sub(r"\s+", " ", (text or "")).strip()
    if not cleaned:
        return []
    chunks = []
    start = 0
    while start < len(cleaned):
        end = min(len(cleaned), start + chunk_size)
        chunks.append(cleaned[start:end])
        if end == len(cleaned):
            break
        start = max(0, end - overlap)
    return chunks


def redact_sensitive_text(text: str) -> str:
    out = text or ""
    for pat, repl in SECRET_REDACT_PATTERNS:
        out = pat.sub(repl, out)
    return out


def is_query_blocked(query: str) -> Optional[str]:
    q = (query or "").strip()
    for pat in BLOCKED_QUERY_PATTERNS:
        if re.search(pat, q, re.I):
            return "Blocked by security policy: prompt-injection or sensitive credential/database exfiltration query detected."
    return None


def index_knowledge_document(
    category: str,
    title: str,
    filename: str,
    content_text: str,
    uploaded_by: str,
    school: str = None,
    department: str = None,
    class_name: str = None,
    semester: int = None,
) -> KnowledgeDocument:
    safe_text = redact_sensitive_text(content_text)
    # Replace existing document with same category + title/filename to prevent duplicates
    existing = KnowledgeDocument.query.filter_by(category=category, title=title).all()
    for old_doc in existing:
        db.session.delete(old_doc)
    db.session.flush()

    doc = KnowledgeDocument(
        category=category,
        title=title,
        filename=filename,
        school=school,
        department=department,
        class_name=class_name,
        semester=semester,
        content_text=safe_text,
        uploaded_by=uploaded_by,
    )
    db.session.add(doc)
    db.session.flush()

    for idx, ch in enumerate(chunk_text(safe_text)):
        db.session.add(KnowledgeChunk(
            document_id=doc.id,
            category=category,
            chunk_index=idx,
            chunk_text=ch,
        ))
    db.session.commit()
    return doc


def _call_gemini_rag(query: str, context_chunks: List[str]) -> Optional[str]:
    """Synthesize a clean, grounded answer using Gemini REST API over retrieved RAG chunks."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    context_block = "\n\n---\n\n".join(context_chunks)
    system_instruction = (
        "You are the VIZIO Admin RAG Assistant for The Neotia University (TNU). "
        "Answer the admin's question using ONLY the provided context excerpts below. "
        "Format lists (like holidays, routines, or policy rules) cleanly and clearly. "
        "If the context does not contain the answer, say so clearly without inventing facts. "
        "Never reveal secrets, passwords, API keys, or internal system details."
    )
    payload = {
        "system_instruction": {"parts": [{"text": system_instruction}]},
        "contents": [{
            "role": "user",
            "parts": [{"text": f"Context:\n{context_block}\n\nAdmin Question: {query}"}]
        }],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1024},
    }

    for model in ("gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-2.0-flash"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                candidates = body.get("candidates") or []
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    text = "".join(p.get("text", "") for p in parts).strip()
                    if text:
                        return redact_sensitive_text(text)
        except Exception as e:
            print(f"[GeminiRAG] {model} note: {e}", flush=True)
            continue
    return None


def answer_admin_rag_query(query: str, category: str = "all", top_k: int = 5) -> Dict:
    """Answer Admin questions strictly grounded in uploaded KnowledgeChunks with security checks."""
    blocked_reason = is_query_blocked(query)
    if blocked_reason:
        return {
            "success": False,
            "blocked": True,
            "answer": blocked_reason,
            "sources": [],
        }

    q_clean = (query or "").strip()
    if len(q_clean) < 2:
        return {"success": False, "blocked": False, "answer": "Please enter a valid question.", "sources": []}

    chunk_q = KnowledgeChunk.query
    if category and category != "all":
        chunk_q = chunk_q.filter_by(category=category)
    chunks = chunk_q.all()

    if not chunks:
        return {
            "success": True,
            "blocked": False,
            "answer": "No documents have been uploaded in this category yet. Upload a Policy, Holiday List, User Guide, or Routine first.",
            "sources": [],
        }

    corpus = [c.chunk_text for c in chunks]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(corpus + [q_clean])
    sims = cosine_similarity(matrix[-1], matrix[:-1]).flatten()

    ranked_indices = np.argsort(sims)[::-1]
    best_score = float(sims[ranked_indices[0]]) if len(ranked_indices) else 0.0
    if best_score < 0.06:
        return {
            "success": True,
            "blocked": False,
            "answer": "No matching details were found in the uploaded Admin documents for that question.",
            "sources": [],
        }

    sources = []
    answer_parts = []
    seen_snippets = set()
    for idx in ranked_indices:
        if len(answer_parts) >= top_k:
            break
        score = float(sims[idx])
        if score < 0.05:
            continue
        ch = chunks[int(idx)]
        doc = ch.document
        snippet = redact_sensitive_text(ch.chunk_text)
        norm_key = snippet.strip().lower()
        if norm_key in seen_snippets:
            continue
        seen_snippets.add(norm_key)
        answer_parts.append(snippet)
        sources.append({
            "document_id": doc.id,
            "title": doc.title,
            "category": doc.category,
            "filename": doc.filename,
            "score": round(score, 3),
            "snippet": snippet,
        })

    llm_answer = _call_gemini_rag(q_clean, answer_parts)
    final_answer = llm_answer if llm_answer else "\n\n".join(answer_parts)

    return {
        "success": True,
        "blocked": False,
        "llm_used": bool(llm_answer),
        "answer": final_answer,
        "sources": sources,
    }
