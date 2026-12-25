"""
The Neotia University (TNU) Academic Structure
Single source of truth for Schools/Disciplines, Departments, and Programs/Classes.
"""

TNU_ACADEMICS = {
    "School of Technology": {
        "discipline": "Engineering & Computer Applications",
        "departments": {
            "Computer Science & Engineering": [
                {"name": "Diploma in Artificial Intelligence & Machine Learning (AI & ML)", "duration": "3 Years"},
                {"name": "B.Tech in CSE (Artificial Intelligence and Robotics)", "duration": "4 Years"},
                {"name": "B.Tech in CSE (Artificial Intelligence and Cyber Security)", "duration": "4 Years"},
                {"name": "B.Tech in CSE (Artificial Intelligence and Data Science)", "duration": "4 Years"},
                {"name": "B.Tech in CSE (Artificial Intelligence and Machine Learning)", "duration": "4 Years"},
                {"name": "B.Tech in CSE (Lateral Entry)", "duration": "3 Years"},
                {"name": "Bachelor of Computer Application (BCA)", "duration": "4 Years"},
                {"name": "M.Tech in Artificial Intelligence and Machine Learning (AIML)", "duration": "2 Years"},
                {"name": "Master of Computer Applications (MCA)", "duration": "2 Years"},
                {"name": "Ph.D. in Computer Science & Engineering", "duration": "3-5 Years"},
            ],
            "Robotics & Automation": [
                {"name": "B.Tech in CSE (Artificial Intelligence and Robotics)", "duration": "4 Years"},
                {"name": "Ph.D. in Robotics and Automation", "duration": "3-5 Years"},
            ],
            "Electrical Engineering": [
                {"name": "B.Tech in Electrical Engineering", "duration": "4 Years"},
                {"name": "Ph.D. in Electrical Engineering", "duration": "3-5 Years"},
            ],
            "Mechanical Engineering": [
                {"name": "B.Tech in Mechanical Engineering", "duration": "4 Years"},
            ],
        },
    },
    "School of Integrated Sciences": {
        "discipline": "Bio Science / Integrated Sciences",
        "departments": {
            "Biotechnology": [
                {"name": "B.Sc. (Hons.) / (Hons. with Research) in Biotechnology", "duration": "4 Years"},
                {"name": "B.Sc. (Hons.) / (Hons. with Research) in Microbiology", "duration": "4 Years"},
                {"name": "M.Sc. in Biotechnology", "duration": "2 Years"},
                {"name": "M.Sc. in Microbiology", "duration": "2 Years"},
                {"name": "M.Sc. in Bioinformatics and AI", "duration": "2 Years"},
                {"name": "Ph.D. in Biotechnology / Microbiology", "duration": "3-5 Years"},
            ],
            "Basic Science": [
                {"name": "Ph.D. in Physics / Chemistry / Mathematics", "duration": "3-5 Years"},
            ],
        },
    },
    "School of Agriculture and Allied Sciences": {
        "discipline": "Agriculture",
        "departments": {
            "Agronomy": [
                {"name": "Diploma in Agriculture", "duration": "2 Years"},
                {"name": "B.Sc. (Hons.) Agriculture", "duration": "4 Years"},
                {"name": "M.Sc. Agriculture in Agronomy", "duration": "2 Years"},
                {"name": "Ph.D. in Agronomy", "duration": "3-5 Years"},
            ],
            "Soil Science and Agricultural Chemistry": [
                {"name": "M.Sc. Agriculture in Soil Science", "duration": "2 Years"},
            ],
            "Horticulture & Food Science": [
                {"name": "B.Sc. (Hons.) in Food Technology", "duration": "4 Years"},
                {"name": "M.Sc. Agriculture in Horticulture", "duration": "2 Years"},
                {"name": "Ph.D. in Horticulture & Food Science", "duration": "3-5 Years"},
            ],
            "Genetics and Plant Breeding": [
                {"name": "M.Sc. Agriculture in Genetics and Plant Breeding", "duration": "2 Years"},
                {"name": "Ph.D. in Genetics and Plant Breeding", "duration": "3-5 Years"},
            ],
            "Agricultural Economics & Agribusiness": [
                {"name": "B.Sc. (Hons.) in Agribusiness Management", "duration": "4 Years"},
                {"name": "Ph.D. in Agriculture Economics", "duration": "3-5 Years"},
            ],
            "Agricultural Extension & Engineering": [
                {"name": "M.Sc. in Geoinformatics", "duration": "2 Years"},
                {"name": "Ph.D. in Agricultural Extension", "duration": "3-5 Years"},
                {"name": "Ph.D. in Agricultural Engineering", "duration": "3-5 Years"},
            ],
            "Plant Pathology & Allied Sciences": [
                {"name": "Ph.D. in Plant Pathology", "duration": "3-5 Years"},
            ],
        },
    },
    "School of Fisheries Science": {
        "discipline": "Fisheries Science",
        "departments": {
            "Aquaculture": [
                {"name": "Bachelor of Fisheries Science (B.F.Sc.)", "duration": "4 Years"},
                {"name": "Master of Fisheries Science (M.F.Sc.)", "duration": "2 Years"},
                {"name": "Ph.D. in Aquaculture", "duration": "3-5 Years"},
            ],
            "Aquatic Animal Health Management": [
                {"name": "Ph.D. in Aquatic Animal Health", "duration": "3-5 Years"},
            ],
            "Fisheries Resource & Processing": [
                {"name": "Bachelor of Fisheries Science (B.F.Sc.)", "duration": "4 Years"},
                {"name": "Master of Fisheries Science (M.F.Sc.)", "duration": "2 Years"},
            ],
        },
    },
    "School of Pharmacy": {
        "discipline": "Pharmacy",
        "departments": {
            "Pharmaceutics": [
                {"name": "Diploma of Pharmacy (D.Pharm)", "duration": "2 Years"},
                {"name": "Bachelor of Pharmacy (B.Pharm)", "duration": "4 Years"},
                {"name": "Bachelor of Pharmacy (B.Pharm) – Lateral Entry", "duration": "3 Years"},
                {"name": "M.Pharm in Pharmaceutics", "duration": "2 Years"},
                {"name": "M.Pharm in Industrial Pharmacy", "duration": "2 Years"},
                {"name": "Ph.D. in Pharmacy", "duration": "3-5 Years"},
            ],
            "Pharmacology": [
                {"name": "M.Pharm in Pharmacology", "duration": "2 Years"},
            ],
            "Pharmaceutical Analysis & Chemistry": [
                {"name": "M.Pharm in Pharmaceutical Analysis", "duration": "2 Years"},
            ],
            "Pharmacognosy": [
                {"name": "M.Pharm in Pharmacognosy", "duration": "2 Years"},
            ],
        },
    },
    "School of Health Sciences": {
        "discipline": "Health Science & Allied Healthcare",
        "departments": {
            "Physiotherapy": [
                {"name": "Bachelor of Physiotherapy (BPT)", "duration": "4.5 Years"},
                {"name": "Bachelor of Physiotherapy (BPT) – Lateral Entry", "duration": "3.5 Years"},
                {"name": "Master of Physiotherapy (MPT)", "duration": "2 Years"},
                {"name": "Ph.D. in Physiotherapy", "duration": "3-5 Years"},
            ],
            "Optometry": [
                {"name": "Bachelor of Optometry (B.Optom)", "duration": "4 Years"},
                {"name": "Bachelor of Optometry (B.Optom) – Lateral Entry", "duration": "3 Years"},
            ],
            "Medical Laboratory Technology": [
                {"name": "Bachelor of Medical Laboratory Technology (B.M.L.T / BMLS)", "duration": "4 Years"},
                {"name": "B.M.L.T – Lateral Entry", "duration": "3 Years"},
            ],
            "Medical Radiology & Imaging Technology": [
                {"name": "Bachelor of Medical Radiology and Imaging Technology (BMRIT)", "duration": "4 Years"},
                {"name": "BMRIT – Lateral Entry", "duration": "3 Years"},
            ],
            "Operation Theatre & Critical Care": [
                {"name": "Bachelor in Anesthesia and Operation Theatre Technology (BOTAT)", "duration": "4 Years"},
                {"name": "B.Sc. in Critical Care Technology (BCCT)", "duration": "4 Years"},
            ],
            "Nutrition and Dietetics": [
                {"name": "Bachelor of Nutrition and Dietetics (Hons.)", "duration": "4 Years"},
            ],
            "Hospital Management": [
                {"name": "Bachelor in Hospital Management (BHM)", "duration": "4 Years"},
                {"name": "Masters in Hospital Management (MHM)", "duration": "2 Years"},
                {"name": "Ph.D. in Hospital Management", "duration": "3-5 Years"},
            ],
            "Applied Psychology & Rehabilitation": [
                {"name": "Bachelor of Psychology / Applied Psychology", "duration": "4 Years"},
                {"name": "B.Sc. in Rehabilitation Education in Neurodevelopmental Disorder", "duration": "4 Years"},
                {"name": "M.Sc. in Applied Psychology", "duration": "2 Years"},
                {"name": "Ph.D. in Applied Psychology", "duration": "3-5 Years"},
            ],
        },
    },
    "School of Nursing": {
        "discipline": "Nursing",
        "departments": {
            "Nursing": [
                {"name": "General Nursing Midwifery (GNM)", "duration": "3 Years"},
                {"name": "B.Sc. Nursing", "duration": "4 Years"},
                {"name": "Post Basic B.Sc. Nursing", "duration": "2 Years"},
                {"name": "M.Sc. Nursing (Clinical Specialist)", "duration": "2 Years"},
            ],
        },
    },
    "School of Hospitality & Culinary Art": {
        "discipline": "Hospitality, Hotel and Culinary Art",
        "departments": {
            "Hospitality & Hotel Administration": [
                {"name": "B.Sc. in Hospitality & Hotel Administration", "duration": "4 Years"},
                {"name": "MBA in Hospitality Management", "duration": "2 Years"},
            ],
            "Hotel Administration & Culinary Art": [
                {"name": "B.Sc. in Hotel Administration & Culinary Art", "duration": "4 Years"},
            ],
        },
    },
    "School of Humanities, Management and Social Sciences": {
        "discipline": "Humanities, Management, Commerce & Design",
        "departments": {
            "Management Studies": [
                {"name": "BBA (Hons.)", "duration": "4 Years"},
                {"name": "BBA (Hons.) in Digital Marketing", "duration": "4 Years"},
                {"name": "BBA (Hons.) in Logistics & Supply Chain Management", "duration": "4 Years"},
                {"name": "BBA (Hons.) in Marketing Management", "duration": "4 Years"},
                {"name": "BBA (Hons.) in Fintech", "duration": "4 Years"},
                {"name": "BBA (Hons.) in Business Analytics", "duration": "4 Years"},
                {"name": "B.Com (Hons.) in Banking and Capital Market", "duration": "4 Years"},
                {"name": "MBA in Fintech", "duration": "2 Years"},
                {"name": "MBA in Marketing", "duration": "2 Years"},
                {"name": "MBA in HR", "duration": "2 Years"},
                {"name": "MBA in Business Analytics", "duration": "2 Years"},
                {"name": "Ph.D. in Management", "duration": "3-5 Years"},
            ],
            "English": [
                {"name": "Bachelor of Arts (B.A.) (Government Job & Competitive Examinations)", "duration": "4 Years"},
                {"name": "Ph.D. in English", "duration": "3-5 Years"},
            ],
            "Journalism and Mass Communication": [
                {"name": "B.A. Journalism and Mass Communication (BAJM)", "duration": "4 Years"},
            ],
            "Design & Animation": [
                {"name": "B.Sc. Animation with Applied AI", "duration": "4 Years"},
                {"name": "Bachelor of Design (B.Des) in Fashion Design", "duration": "4 Years"},
            ],
            "Education": [
                {"name": "B.Ed.", "duration": "2 Years"},
            ],
        },
    },
    "School of Legal Studies": {
        "discipline": "Legal Studies",
        "departments": {
            "Department of Law": [
                {"name": "BBA LL.B. (Hons.)", "duration": "5 Years"},
                {"name": "BA LL.B. (Hons.)", "duration": "5 Years"},
                {"name": "LL.B.", "duration": "3 Years"},
                {"name": "Master of Laws (LL.M.)", "duration": "2 Years"},
                {"name": "Ph.D. in Law", "duration": "3-5 Years"},
            ],
        },
    },
    "School of Maritime Studies": {
        "discipline": "Maritime Studies",
        "departments": {
            "Marine Engineering": [
                {"name": "B.Tech Marine Engineering", "duration": "4 Years"},
                {"name": "B.Tech Marine Engineering – Lateral Entry", "duration": "3 Years"},
                {"name": "PG Diploma / Graduate Marine Engineering (GME)", "duration": "1-2 Years"},
            ],
            "Nautical Science": [
                {"name": "Diploma in Nautical Science (DNS)", "duration": "1 Year"},
                {"name": "B.Sc. Nautical Science", "duration": "3 Years"},
            ],
        },
    },
    "School of Skill Development and Vocational Studies": {
        "discipline": "Vocational Studies & Engineering Diplomas",
        "departments": {
            "Automobile Servicing Technology": [
                {"name": "Diploma in Automobile Servicing Technology", "duration": "1 Year"},
                {"name": "Adv. Diploma in Automobile Servicing Technology", "duration": "2 Years"},
                {"name": "B.Voc in Automobile Servicing Technology", "duration": "3 Years"},
            ],
            "Hospitality Management (Vocational)": [
                {"name": "Diploma / Adv. Diploma / B.Voc in Hospitality Management", "duration": "3 Years"},
            ],
            "Healthcare (Vocational)": [
                {"name": "Diploma / Adv. Diploma / B.Voc in Healthcare", "duration": "3 Years"},
            ],
            "Electronics (Vocational)": [
                {"name": "Diploma / Adv. Diploma / B.Voc in Electronics", "duration": "3 Years"},
            ],
            "Electrical Engineering (Diploma)": [
                {"name": "Diploma in Electrical Engineering", "duration": "3 Years"},
            ],
            "Mechanical Engineering (Diploma)": [
                {"name": "Diploma in Mechanical Engineering", "duration": "3 Years"},
            ],
        },
    },
}
