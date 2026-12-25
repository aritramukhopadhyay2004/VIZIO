"""
VIZIO Desktop CCTV Operator HUD Overlay Module
Provides dark-mode glassmorphism overlay renderer for live CCTV video feeds.
Includes:
 - Silent crowd face detection bounding box rendering
 - Interactive 2.5x mouse scroll-wheel zoom reticle
 - Pinned identity profile card with Live CRUD support (+ Add Field, - Del Field)
 - Red alert card for unrecognized intruders / outsiders
"""

import cv2
import numpy as np
import time
from typing import Dict, Any, List, Optional, Tuple

class VizioHUDOverlay:
    """
    Renders VIZIO AI Surveillance HUD elements on top of raw OpenCV video frames.
    """
    def __init__(self, camera_name: str = "CAM_01 Main"):
        self.camera_name = camera_name
        self.zoom_factor = 1.0
        self.trigger_threshold = 2.5
        self.pinned_cards: List[Dict[str, Any]] = []
        self.active_reticle_center: Tuple[int, int] = (640, 360)
        self.start_time = time.time()
        
    def clear_cards(self):
        """Clear all pinned profile cards for current frame filtering"""
        self.pinned_cards = []

    def set_zoom_factor(self, factor: float):
        """Update current operator scroll zoom factor"""
        self.zoom_factor = max(1.0, min(10.0, factor))
        
    def set_reticle_center(self, center: Tuple[int, int]):
        """Update mouse cursor center position for reticle target"""
        self.active_reticle_center = center
        
    def pin_profile_card(self, person_id: str, name: str, status: str, fields: Dict[str, Any], is_outsider: bool = False):
        """Pin identity profile card to the HUD screen overlay"""
        card = {
            "person_id": person_id,
            "name": name,
            "status": status,
            "fields": fields.copy(),
            "is_outsider": is_outsider,
            "pinned_at": fields.get("time", time.strftime("%H:%M:%S"))
        }
        # Avoid duplicate pins for the same person
        self.pinned_cards = [c for c in self.pinned_cards if c["person_id"] != person_id]
        self.pinned_cards.append(card)
        
    def unpin_profile_card(self, person_id: str):
        """Unpin card from HUD overlay"""
        self.pinned_cards = [c for c in self.pinned_cards if c["person_id"] != person_id]
        
    def update_card_field(self, person_id: str, field_name: str, field_value: Any):
        """Live CRUD: Add/Update field on pinned card"""
        for card in self.pinned_cards:
            if card["person_id"] == person_id:
                card["fields"][field_name] = field_value
                
    def delete_card_field(self, person_id: str, field_name: str):
        """Live CRUD: Remove field from pinned card"""
        for card in self.pinned_cards:
            if card["person_id"] == person_id and field_name in card["fields"]:
                del card["fields"][field_name]

    def render_hud(
        self,
        frame: np.ndarray,
        detected_faces: Optional[List[Dict[str, Any]]] = None,
        attendance_stats: Optional[Dict[str, int]] = None
    ) -> np.ndarray:
        """
        Renders HUD overlays on given OpenCV frame.
        """
        canvas = frame.copy()
        h, w, _ = canvas.shape

        # ---------------------------------------------------------------------
        # 1. Render Detected Face Bounding Boxes
        # ---------------------------------------------------------------------
        if detected_faces:
            for face in detected_faces:
                bbox = face.get("bbox", (0, 0, 0, 0))
                x, y, bw, bh = bbox
                name = face.get("name", "Unknown")
                score = face.get("score", 0.0)
                is_alert = face.get("is_outsider", False)

                box_color = (49, 49, 255) if is_alert else (65, 255, 0)
                cv2.rectangle(canvas, (x, y), (x + bw, y + bh), box_color, 2)
                
                # Label box above bounding box
                label = f"{name} ({int(score * 100)}%)" if not is_alert else "UNKNOWN OUTSIDER"
                label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
                cv2.rectangle(canvas, (x, y - 22), (x + label_size[0] + 8, y), box_color, -1)
                cv2.putText(canvas, label, (x + 4, y - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0) if not is_alert else (255, 255, 255), 1)

        # ---------------------------------------------------------------------
        # 2. Render Reticle Target (Only when zooming)
        # ---------------------------------------------------------------------
        if self.zoom_factor > 1.0:
            cx, cy = self.active_reticle_center
            reticle_r = max(10, int(70 * (self.zoom_factor / 2.5)))
            cv2.circle(canvas, (cx, cy), reticle_r, (0, 238, 252), 1, lineType=cv2.LINE_AA)
            cv2.drawMarker(canvas, (cx, cy), (0, 238, 252), cv2.MARKER_CROSS, 20, 1)

        return canvas
