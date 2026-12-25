"""
TNU Odd Semester (June - December) Weekly Class Routine Generator
Provides realistic default routines across all 12 Schools, Departments, and Programs.
"""

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

SCHOOL_ROUTINES = {
    "School of Technology": {
        "grid": {
            "Mon": ["Maths / Core-1", "Core-2", "Core-3", "English / Elective", "Lab-1 (Prac)", "Lab-1 (Prac)"],
            "Tue": ["Core-3", "Maths / Core-1", "Core-4", "EVS / Elective", "Lab-2 (Prac)", "Lab-2 (Prac)"],
            "Wed": ["Core-2", "Core-4", "Maths / Core-1", "Core-3", "Lab-3 / Workshop (Prac)", "Lab-3 / Workshop (Prac)"],
            "Thu": ["Tutorial", "English / Elective", "Core-2", "Core-4", "Lab-1 (Prac)", "Project / Graphics (Prac)"],
            "Fri": ["EVS / Elective", "Core-3", "Core-1", "Core-2", "Lab-2 (Prac)", "Mentoring"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports / NCC", "Sports / NCC", "-"],
        },
        "sem_subjects": {
            1: {"Maths / Core-1": "Maths-I", "Core-1": "Maths-I", "Core-2": "Programming in C", "Core-3": "Physics", "Core-4": "Basic Electrical", "English / Elective": "English", "EVS / Elective": "EVS", "Lab-1 (Prac)": "C Programming Lab", "Lab-2 (Prac)": "Physics Lab", "Lab-3 / Workshop (Prac)": "Engineering Workshop"},
            3: {"Maths / Core-1": "Maths-III", "Core-1": "Maths-III", "Core-2": "DSA", "Core-3": "OOPs / Digital Electronics", "Core-4": "DBMS / Thermodynamics", "English / Elective": "Discrete Maths", "EVS / Elective": "Professional Ethics", "Lab-1 (Prac)": "DSA Lab", "Lab-2 (Prac)": "DBMS Lab", "Lab-3 / Workshop (Prac)": "OOPs / Digital Lab"},
            5: {"Maths / Core-1": "Operating Systems", "Core-1": "Operating Systems", "Core-2": "Computer Networks", "Core-3": "AI / Power Systems", "Core-4": "Machine Learning", "English / Elective": "Open Elective-I", "EVS / Elective": "Aptitude & Soft Skills", "Lab-1 (Prac)": "AI Lab", "Lab-2 (Prac)": "Networks Lab", "Lab-3 / Workshop (Prac)": "ML Lab"},
            7: {"Maths / Core-1": "Deep Learning / Cyber Sec.", "Core-1": "Deep Learning", "Core-2": "Big Data / Robotics", "Core-3": "Elective-I", "Core-4": "Elective-II", "English / Elective": "Internship Seminar", "EVS / Elective": "Research Seminar", "Lab-1 (Prac)": "Major Project-I", "Lab-2 (Prac)": "Major Project-I", "Lab-3 / Workshop (Prac)": "Project Review"},
            9: {"Maths / Core-1": "Advanced ML", "Core-1": "Advanced DSA / Cloud", "Core-2": "Research Methodology", "Core-3": "Elective-I", "Core-4": "Elective-II", "Lab-1 (Prac)": "Specialized Lab", "Lab-2 (Prac)": "Dissertation", "Lab-3 / Workshop (Prac)": "Dissertation"},
        },
    },
    "School of Integrated Sciences": {
        "grid": {
            "Mon": ["Core-1 Cell / Microbe", "Chemistry", "Maths / Stats", "English", "Chemistry Lab", "Chemistry Lab"],
            "Tue": ["Chemistry", "Core-1", "Core-2 Botany / Zoology", "EVS", "Core-1 Lab", "Core-1 Lab"],
            "Wed": ["Maths / Stats", "Chemistry", "Core-1", "Computer / Bioinfo", "Computer Lab", "Computer Lab"],
            "Thu": ["Core-2", "English", "Chemistry", "Core-2", "Core-2 Lab", "Core-2 Lab"],
            "Fri": ["EVS", "Maths / Stats", "Core-2", "Tutorial", "Seminar", "Mentoring"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports", "Sports", "-"],
        },
        "sem_subjects": {
            1: {"Core-1 Cell / Microbe": "Cell Biology", "Core-1": "Cell Biology", "Core-2 Botany / Zoology": "Botany / Zoology", "Core-2": "Botany / Zoology", "Chemistry": "Chemistry-I", "Maths / Stats": "Mathematics"},
            3: {"Core-1 Cell / Microbe": "Biochemistry", "Core-1": "Biochemistry", "Core-2 Botany / Zoology": "Genetics", "Core-2": "Molecular Biology", "Maths / Stats": "Biostatistics"},
            5: {"Core-1 Cell / Microbe": "Immunology", "Core-1": "Immunology", "Core-2 Botany / Zoology": "Genetic Engineering", "Core-2": "Bioinformatics", "Maths / Stats": "Research Methodology"},
            7: {"Core-1 Cell / Microbe": "OJT / Hons. Research", "Core-1": "Advanced Elective", "Core-2 Botany / Zoology": "Dissertation", "Core-2": "Dissertation"},
        },
    },
    "School of Agriculture and Allied Sciences": {
        "grid": {
            "Mon": ["Agronomy", "Soil Science", "Agri. Botany", "English", "Agronomy Prac.", "Agronomy Prac."],
            "Tue": ["Soil Science", "Agri. Chemistry", "Agronomy", "EVS", "Soil Prac.", "Soil Prac."],
            "Wed": ["Agri. Botany", "Agronomy", "Agri. Chemistry", "Maths / Stats", "Botany Prac.", "Botany Prac."],
            "Thu": ["Agri. Chemistry", "English", "Soil Science", "Horticulture", "Chemistry Prac.", "Chemistry Prac."],
            "Fri": ["EVS", "Stats", "Economics / Extension", "Tutorial", "Field Visit", "Field Visit"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports", "Sports", "-"],
        },
        "sem_subjects": {
            1: {"Agronomy": "Agronomy-I", "Agri. Botany": "Agri. Botany", "Agri. Chemistry": "Agri. Chemistry"},
            3: {"Agronomy": "Crop Production", "Soil Science": "Plant Pathology", "Agri. Botany": "Entomology", "Agri. Chemistry": "Genetics", "Economics / Extension": "Agri. Economics"},
            5: {"Agronomy": "Irrigation Management", "Soil Science": "Plant Breeding", "Horticulture": "Horticulture", "Economics / Extension": "Agri. Extension"},
            7: {"Agronomy": "RAWE / OJT", "Soil Science": "Experiential Learning", "Horticulture": "Agri. Project"},
        },
    },
    "School of Fisheries Science": {
        "grid": {
            "Mon": ["Aquaculture-I", "Fish Biology", "Chemistry / Zoology", "English", "Aquaculture Prac.", "Aquaculture Prac."],
            "Tue": ["Fish Biology", "Aquatic Ecology", "Aquaculture-I", "EVS", "Biology Lab", "Biology Lab"],
            "Wed": ["Chemistry", "Aquaculture-I", "Fish Nutrition", "Stats", "Chemistry Lab", "Chemistry Lab"],
            "Thu": ["Aquatic Ecology", "English", "Fish Health", "Fish Processing", "Fish Health Lab", "Fish Health Lab"],
            "Fri": ["EVS", "Stats", "Fisheries Economics", "Tutorial", "Hatchery Visit", "Hatchery Visit"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports", "Sports", "-"],
        },
        "sem_subjects": {
            3: {"Aquaculture-I": "Inland Fisheries", "Fish Biology": "Fish Nutrition", "Fish Health": "Fish Health", "Fish Processing": "Fish Processing Tech."},
            5: {"Aquaculture-I": "Coastal Aquaculture", "Fish Biology": "Fish Genetics", "Fisheries Economics": "Fisheries Resource Mgmt."},
            7: {"Aquaculture-I": "Hatchery Management", "Fish Biology": "Internship / OJT", "Fish Processing": "Project"},
        },
    },
    "School of Pharmacy": {
        "grid": {
            "Mon": ["Pharmaceutics", "Pharma Chemistry", "Anatomy / Pharmacology", "English / Maths", "Pharmaceutics Lab", "Pharmaceutics Lab"],
            "Tue": ["Pharma Chemistry", "Pharmacognosy", "Pharmaceutics", "EVS / Computer", "Chemistry Lab", "Chemistry Lab"],
            "Wed": ["Anatomy / Pharmacology", "Pharmaceutics", "Pharma Chemistry", "Pharmacognosy", "Pharmacology Lab", "Pharmacology Lab"],
            "Thu": ["Pharmacognosy", "English / Maths", "Pharmacology", "Pharma Analysis", "Pharmacognosy Lab", "Pharmacognosy Lab"],
            "Fri": ["EVS / Computer", "Tutorial", "Pharma Analysis", "Pharmaceutics", "Analysis Lab", "Mentoring"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports", "Sports", "-"],
        },
        "sem_subjects": {
            1: {"Pharmaceutics": "Pharmaceutics-I", "Pharma Chemistry": "Pharma Chemistry-I", "Anatomy / Pharmacology": "Human Anatomy", "Pharmacognosy": "Pharmacognosy-I"},
            3: {"Pharmaceutics": "Pharmaceutics-II", "Pharma Chemistry": "Pharma Chemistry-II", "Anatomy / Pharmacology": "Pharmacology-I", "Pharmacognosy": "Pharmacognosy-II"},
            5: {"Pharmaceutics": "Industrial Pharmacy", "Pharma Chemistry": "Medicinal Chemistry", "Anatomy / Pharmacology": "Pharmacology-II", "Pharma Analysis": "Pharma Analysis"},
            7: {"Pharmaceutics": "Novel Drug Delivery", "Anatomy / Pharmacology": "Clinical Pharmacy", "Pharma Analysis": "Pharmacy Project"},
        },
    },
    "School of Health Sciences": {
        "grid": {
            "Mon": ["Anatomy", "Physiology", "Core-1", "English", "Anatomy / Core Lab", "Anatomy / Core Lab"],
            "Tue": ["Physiology", "Biochemistry", "Anatomy", "EVS", "Physiology Lab", "Physiology Lab"],
            "Wed": ["Core-1", "Anatomy", "Physiology", "Computer / Psychology", "Core Lab-1", "Core Lab-1"],
            "Thu": ["Biochemistry", "English", "Core-2", "Core-1", "Core Lab-2", "Core Lab-2"],
            "Fri": ["EVS", "Core-2", "Tutorial", "Clinical Posting", "Clinical Posting", "Mentoring"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports", "Sports", "-"],
        },
        "sem_subjects": {
            1: {"Core-1": "Intro to Profession", "Core-2": "Basic Healthcare"},
            3: {"Anatomy": "Pathology", "Physiology": "Microbiology", "Biochemistry": "Pharmacology", "Core-1": "Core Subject-I"},
            5: {"Core-1": "Core Subject-II", "Core-2": "Community Health", "Biochemistry": "Research Methodology"},
            7: {"Core-1": "Advanced Core", "Core-2": "OJT / Internship", "Anatomy": "Case Presentation"},
        },
    },
    "School of Nursing": {
        "grid": {
            "Mon": ["Anatomy", "Physiology", "Nursing Foundation", "English", "Nursing Lab", "Nursing Lab"],
            "Tue": ["Physiology", "Nutrition", "Anatomy", "EVS / Psychology", "Nutrition Lab", "Nutrition Lab"],
            "Wed": ["Nursing Foundation", "Anatomy", "Physiology", "Microbiology", "Clinical Posting", "Clinical Posting"],
            "Thu": ["Nutrition", "English", "Psychology", "Nursing Foundation", "Clinical Posting", "Clinical Posting"],
            "Fri": ["Microbiology", "Psychology", "Tutorial", "Community Health", "Clinical Posting", "Mentoring"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports", "Sports", "-"],
        },
        "sem_subjects": {
            3: {"Nursing Foundation": "Medical-Surgical Nursing-I", "Anatomy": "Pharmacology", "Physiology": "Pathology", "Community Health": "Community Health-I"},
            5: {"Nursing Foundation": "Medical-Surgical Nursing-II", "Nutrition": "Child Health Nursing", "Psychology": "Mental Health Nursing", "Microbiology": "Nursing Research"},
            7: {"Nursing Foundation": "Mgmt. of Nursing Services", "Community Health": "Community Health-II"},
        },
    },
    "School of Hospitality & Culinary Art": {
        "grid": {
            "Mon": ["Food Production", "F&B Service", "Front Office", "English", "Kitchen Practical", "Kitchen Practical"],
            "Tue": ["F&B Service", "Housekeeping", "Food Production", "EVS", "F&B Practical", "F&B Practical"],
            "Wed": ["Front Office", "Food Production", "Housekeeping", "Computer / Accounts", "Front Office Prac.", "Front Office Prac."],
            "Thu": ["Housekeeping", "English", "F&B Service", "Nutrition / Hygiene", "Housekeeping Prac.", "Housekeeping Prac."],
            "Fri": ["EVS", "Accounts", "Tutorial", "Bakery / Culinary", "Bakery Practical", "Mentoring"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports", "Sports", "-"],
        },
        "sem_subjects": {
            1: {"Food Production": "Food Production-I", "F&B Service": "F&B Service-I", "Front Office": "Front Office-I", "Housekeeping": "Housekeeping-I"},
            3: {"Food Production": "Food Production-II", "F&B Service": "F&B Service-II", "Front Office": "Front Office-II", "Housekeeping": "Housekeeping-II"},
            5: {"Food Production": "Advanced Culinary", "F&B Service": "Bar Management", "Front Office": "Revenue Management", "Housekeeping": "Hospitality HR & Mktg"},
            7: {"Food Production": "Industrial Training / OJT", "F&B Service": "Hospitality Project"},
        },
    },
    "School of Humanities, Management and Social Sciences": {
        "grid": {
            "Mon": ["Core-1", "Core-2", "Core-3", "English / Elective", "Practical / Studio / Lab", "Practical / Studio / Lab"],
            "Tue": ["Core-3", "Core-1", "Core-4", "EVS / Computer", "Practical / Studio / Lab", "Practical / Studio / Lab"],
            "Wed": ["Core-2", "Core-4", "Core-1", "Core-3", "Tutorial / Workshop", "Workshop"],
            "Thu": ["Tutorial", "Elective", "Core-2", "Core-4", "Project / Studio", "Project / Studio"],
            "Fri": ["EVS / Computer", "Core-3", "Core-1", "Seminar", "Presentation", "Mentoring"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports", "Sports", "-"],
        },
        "sem_subjects": {
            1: {"Core-1": "Principles of Management", "Core-2": "Business Economics", "Core-3": "Financial Accounting", "Core-4": "Computer Applications"},
            3: {"Core-1": "Marketing Management", "Core-2": "Human Resource Mgmt.", "Core-3": "Corporate Finance", "Core-4": "Business Law"},
            5: {"Core-1": "Specialization Core-I", "Core-2": "Specialization Core-II", "Core-3": "Research Methodology", "Core-4": "Elective"},
            7: {"Core-1": "OJT / Internship", "Core-2": "Hons. with Research", "Core-3": "Dissertation"},
        },
    },
    "School of Legal Studies": {
        "grid": {
            "Mon": ["Law Core-1", "Law Core-2", "BA / BBA Core", "English", "Moot Court / Drafting", "Moot Court / Drafting"],
            "Tue": ["Law Core-2", "Law Core-3", "Law Core-1", "EVS / Computer", "Legal Research Lab", "Legal Research Lab"],
            "Wed": ["BA / BBA Core", "Law Core-1", "Law Core-3", "Law Core-2", "Tutorial", "Seminar"],
            "Thu": ["Tutorial", "English", "Law Core-3", "BA / BBA Core", "Court Visit / Clinic", "Court Visit / Clinic"],
            "Fri": ["EVS / Computer", "Law Core-1", "Seminar", "Elective", "Presentation", "Mentoring"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports", "Sports", "-"],
        },
        "sem_subjects": {
            1: {"Law Core-1": "Legal Methods", "Law Core-2": "Law of Torts", "Law Core-3": "Contract-I", "BA / BBA Core": "Pol. Science / Mgmt-I"},
            3: {"Law Core-1": "Constitutional Law-I", "Law Core-2": "Contract-II", "Law Core-3": "Family Law-I", "BA / BBA Core": "Economics / Mgmt-II"},
            5: {"Law Core-1": "Constitutional Law-II", "Law Core-2": "Criminal Law", "Law Core-3": "Property Law", "BA / BBA Core": "Administrative Law"},
            7: {"Law Core-1": "Civil Procedure Code", "Law Core-2": "Law of Evidence", "Law Core-3": "Company Law"},
            9: {"Law Core-1": "Drafting & Pleading", "Law Core-2": "Professional Ethics", "Law Core-3": "Legal Internship"},
        },
    },
    "School of Maritime Studies": {
        "grid": {
            "Mon": ["Maths / Navigation", "Physics / Marine Engg.", "Core-1", "English", "Workshop / Simulator", "Workshop / Simulator"],
            "Tue": ["Core-1", "Maths / Navigation", "Core-2", "EVS / Safety", "Lab / Simulator", "Lab / Simulator"],
            "Wed": ["Physics / Marine Engg.", "Core-2", "Maths", "Core-1", "Workshop", "Workshop"],
            "Thu": ["Tutorial", "English", "Core-2", "Safety / Seamanship", "Practical", "Practical"],
            "Fri": ["Safety", "Core-1", "Tutorial", "Core-2", "Parade / PT", "Mentoring"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports / Parade", "Sports / Parade", "-"],
        },
        "sem_subjects": {
            1: {"Maths / Navigation": "Applied Maths", "Physics / Marine Engg.": "Marine Physics", "Core-1": "Navigation-I / Marine Engg-I", "Core-2": "Maritime Safety"},
            3: {"Maths / Navigation": "Navigation-II", "Physics / Marine Engg.": "Marine Engines", "Core-1": "Seamanship", "Core-2": "Marine Electrical & Met."},
            5: {"Maths / Navigation": "Advanced Navigation", "Physics / Marine Engg.": "Marine Machinery", "Core-1": "Cargo Handling", "Core-2": "Control Systems"},
            7: {"Core-1": "Ship Management", "Core-2": "Maritime Law & Pre-Sea"},
        },
    },
    "School of Skill Development and Vocational Studies": {
        "grid": {
            "Mon": ["Core-1", "Core-2", "Maths / English", "EVS / Computer", "Workshop / Lab-1", "Workshop / Lab-1"],
            "Tue": ["Core-2", "Core-3", "Core-1", "English", "Workshop / Lab-2", "Workshop / Lab-2"],
            "Wed": ["Core-3", "Core-1", "Core-2", "Computer", "Practical", "Practical"],
            "Thu": ["Tutorial", "EVS", "Core-3", "Core-2", "Industry Practical", "Industry Practical"],
            "Fri": ["English", "Core-1", "Tutorial", "Soft Skill", "Project", "Mentoring"],
            "Sat": ["Remedial", "MOOC", "Library", "Sports", "Sports", "-"],
        },
        "sem_subjects": {
            1: {"Core-1": "Core Trade-I", "Core-2": "Core Trade-II", "Core-3": "Trade Theory"},
            3: {"Core-1": "Core Trade-III", "Core-2": "Core Trade-IV", "Core-3": "Vocational Elective"},
            5: {"Core-1": "Advanced Trade", "Core-2": "Entrepreneurship", "Core-3": "OJT / Internship"},
        },
    },
}


def get_default_weekly_routine(school: str, department: str = "", class_name: str = "", semester: int = 1):
    """Return a dict {day: [{period, subject, is_practical}, ...]} for the given TNU school/program/semester."""
    if "Ph.D." in (class_name or ""):
        phd_grid = {
            "Mon": ["Research Methodology", "Course Work-I", "Course Work-II", "Self Study", "Library Research", "Library Research"],
            "Tue": ["Research Methodology", "Course Work-I", "Course Work-II", "Self Study", "Lab / Literature", "Lab / Literature"],
            "Wed": ["Research Methodology", "Course Work-I", "Course Work-II", "Seminar Prep", "Research Work", "Research Work"],
            "Thu": ["Literature Review", "Literature Review", "Seminar", "Department Colloquium", "Research Work", "Research Work"],
            "Fri": ["Data Analysis", "Paper Writing", "Tutorial", "Guide Meeting", "Research Presentation", "Research Presentation"],
            "Sat": ["MOOC", "Library", "Library", "Research Ethics", "-", "-"],
        }
        return {
            day: [
                {"period": idx + 1, "subject": subj, "is_practical": idx in (4, 5) and subj != "-"}
                for idx, subj in enumerate(slots)
            ]
            for day, slots in phd_grid.items()
        }

    cfg = SCHOOL_ROUTINES.get(school) or SCHOOL_ROUTINES["School of Technology"]
    grid = cfg["grid"]
    sem_map = cfg.get("sem_subjects", {}).get(int(semester), cfg.get("sem_subjects", {}).get(1, {}))

    result = {}
    for day in DAYS:
        slots = grid[day]
        day_list = []
        for idx, raw_subj in enumerate(slots):
            subj = sem_map.get(raw_subj, raw_subj)
            is_prac = (idx in (4, 5) and day != "Sat" and "Mentoring" not in subj and subj != "-")
            day_list.append({
                "period": idx + 1,
                "subject": subj,
                "is_practical": is_prac,
            })
        result[day] = day_list
    return result
