"""
AGSIS - Scheme Seed Data (Maharashtra Focused)
Verified government schemes for Maharashtra state and central schemes applicable to Maharashtra.
All information sourced from official government portals (mahadbt.maharashtra.gov.in, aaplesarkar.mahaonline.gov.in, etc.).
Last verified: 2024-11
"""
from datetime import datetime, timezone

SEED_SCHEMES = [
    # ─────────────────── MAHARASHTRA HIGHER EDUCATION SCHOLARSHIPS ───────────────────
    {
        "id": "MAHA-RCSM-EBC-SCHOLARSHIP",
        "scheme_name": "Rajarshi Chhatrapati Shahu Maharaj Shikshan Shulkh Shishyavrutti Yojna (EBC)",
        "scheme_name_mr": "राजर्षी छत्रपती शाहू महाराज शिक्षण शुल्क शिष्यवृत्ती योजना (ईबीसी)",
        "department": "Higher & Technical Education Department, Government of Maharashtra",
        "administering_authority": "Directorate of Higher Education (DHE) / Directorate of Technical Education (DTE), Maharashtra",
        "category": "education",
        "jurisdiction": "state",
        "applicable_state": "maharashtra",
        "target_beneficiaries": ["student", "undergraduate", "postgraduate", "EBC", "general", "OBC"],
        "description": (
            "Flagship Maharashtra state scheme providing 50% tuition fee and 50% exam fee reimbursement "
            "to economically weaker students admitted to approved government, aided, and un-aided private colleges "
            "for degree/diploma courses in Engineering, Medical, Arts, Science, Commerce, and Pharmacy."
        ),
        "benefits": "50% waiver/reimbursement of tuition fees and exam fees for approved professional and non-professional courses in Maharashtra",
        "benefit_amount": None,
        "benefit_amount_verified": False,
        "eligibility_summary": (
            "Maharashtra state domicile student. Admitted through CAP (Centralized Admission Process). "
            "Annual family income must be ≤ ₹8,00,000. Minimum attendance criteria as per university norms. "
            "Applicable for maximum 2 children from the same family."
        ),
        "eligibility_rules": {
            "max_annual_income": 800000,
            "state": "maharashtra",
            "jurisdiction": "state",
            "min_education": "higher_secondary",
            "occupations": ["student"],
            "source_reference": "MahaDBT Official Portal - Higher Education Dept, Govt of Maharashtra",
        },
        "required_documents": [
            {"name": "Maharashtra Domicile Certificate", "is_mandatory": True, "description": "Issued by Competent Authority / Tehsildar in Maharashtra"},
            {"name": "Income Certificate (≤ ₹8,00,000)", "is_mandatory": True, "description": "Current FY Income Certificate issued by Tehsildar or Sub-Divisional Officer"},
            {"name": "CAP Allotment Letter", "is_mandatory": True, "description": "Proof of admission through Centralized Admission Process"},
            {"name": "Previous Qualifying Marksheet (Class 12 / Diploma)", "is_mandatory": True, "description": "Marksheet of previous qualifying exam"},
            {"name": "Aadhaar Card linked to Bank Account", "is_mandatory": True, "description": "Aadhaar linked to bank for DBT transfer"},
            {"name": "College Fee Receipt / Bonafide Certificate", "is_mandatory": True, "description": "Receipt of current year admission fees"},
            {"name": "Declaration / Undertaking of Family", "is_mandatory": True, "description": "Self-declaration for beneficiary count limit (max 2 children)"},
        ],
        "optional_documents": [
            {"name": "Ration Card", "is_mandatory": False, "description": "To verify number of children in family"},
        ],
        "application_procedure": (
            "1. Register on Maharashtra State DBT Portal (mahadbt.maharashtra.gov.in)\n"
            "2. Complete profile and link Aadhaar via OTP authentication\n"
            "3. Select Department of Higher / Technical Education -> Rajarshi Chhatrapati Shahu Maharaj Scheme\n"
            "4. Upload required documents (Domicile, Income Certificate, CAP letter, Fee Receipt)\n"
            "5. Submit form online and submit hardcopy to college scrutiny committee\n"
            "6. Department approves and funds are credited via DBT directly"
        ),
        "official_portal_url": "https://mahadbt.maharashtra.gov.in",
        "official_source_url": "https://mahadbt.maharashtra.gov.in",
        "source_title": "MahaDBT - Government of Maharashtra",
        "last_verified_date": datetime(2024, 11, 15, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },
    {
        "id": "MAHA-PANJABRAO-DESHMUKH-HOSTEL",
        "scheme_name": "Dr. Panjabrao Deshmukh Vasatigruh Nirvah Bhatta Yojna (Hostel Allowance)",
        "scheme_name_mr": "डॉ. पंजाबराव देशमुख वसतिगृह निर्वाह भत्ता योजना",
        "department": "Higher & Technical Education Department, Government of Maharashtra",
        "administering_authority": "Directorate of Technical Education / Higher Education, Maharashtra",
        "category": "education",
        "jurisdiction": "state",
        "applicable_state": "maharashtra",
        "target_beneficiaries": ["student", "children_of_farmers", "children_of_registered_labourers", "undergraduate"],
        "description": (
            "Hostel maintenance allowance for children of registered small landholders/farmers and marginal workers "
            "admitted to professional undergraduate degree courses in Maharashtra, to ensure students from rural backgrounds can reside near colleges."
        ),
        "benefits": "₹30,000/year (for Mumbai, Pune, Nagpur, Aurangabad) or ₹20,000/year (for other districts) for hostel maintenance",
        "benefit_amount": 30000,
        "benefit_amount_verified": True,
        "eligibility_summary": (
            "Maharashtra domicile student enrolled in professional courses (Engineering, Pharmacy, Agriculture, Architecture, etc.). "
            "Family income ≤ ₹8,00,000. Preference to children of Alp-bhudharak (marginal farmers) owning land under prescribed limits."
        ),
        "eligibility_rules": {
            "max_annual_income": 800000,
            "state": "maharashtra",
            "jurisdiction": "state",
            "min_education": "higher_secondary",
            "occupations": ["student"],
            "source_reference": "MahaDBT DTE Circular",
        },
        "required_documents": [
            {"name": "Maharashtra Domicile Certificate", "is_mandatory": True, "description": "Proof of permanent residence in Maharashtra"},
            {"name": "Annual Income Certificate", "is_mandatory": True, "description": "Income certificate up to ₹8,00,000 from Tehsildar"},
            {"name": "Alp-Bhudharak Farmer Certificate / 7/12 & 8A Extract", "is_mandatory": True, "description": "Proof of small landholder farmer family or registered labour"},
            {"name": "Hostel Stay Certificate / Registered Rent Agreement", "is_mandatory": True, "description": "Proof of staying in hostel or rented accommodation"},
            {"name": "College Admission Proof & CAP Allotment", "is_mandatory": True, "description": "Admission verification"},
            {"name": "Aadhaar Card", "is_mandatory": True, "description": "Student Aadhaar"},
        ],
        "optional_documents": [],
        "application_procedure": (
            "1. Apply online through MahaDBT portal under DTE/DHE section\n"
            "2. Upload hostel certificate and farmer parent 7/12 extract\n"
            "3. Verified by college principal and district nodal officer\n"
            "4. Allowance credited directly to student savings bank account in 2 installments"
        ),
        "official_portal_url": "https://mahadbt.maharashtra.gov.in",
        "official_source_url": "https://mahadbt.maharashtra.gov.in",
        "source_title": "Dr. Panjabrao Deshmukh Scheme - Govt of Maharashtra",
        "last_verified_date": datetime(2024, 11, 15, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },
    {
        "id": "MAHA-POST-MATRIC-OBC-SBC",
        "scheme_name": "Post Matric Scholarship to VJNT, OBC and SBC Students (Maharashtra)",
        "scheme_name_mr": "विजाभज, इमाव आणि विमाप्र विद्यार्थ्यांसाठी मॅट्रिकोत्तर शिष्यवृत्ती",
        "department": "OBC, SEBC, VJNT & SBC Welfare Department, Government of Maharashtra",
        "administering_authority": "Directorate of Other Backward Bahujan Welfare, Maharashtra",
        "category": "education",
        "jurisdiction": "state",
        "applicable_state": "maharashtra",
        "target_beneficiaries": ["student", "OBC", "VJNT", "SBC"],
        "description": (
            "Tuition fee reimbursement and examination fee waiver for students belonging to OBC, VJNT, and SBC "
            "categories studying in recognized post-matric institutes across Maharashtra."
        ),
        "benefits": "100% Tuition fees and exam fee waiver in government colleges; 50% to 100% in private aided/unaided colleges",
        "benefit_amount": None,
        "benefit_amount_verified": False,
        "eligibility_summary": (
            "Maharashtra domicile student belonging to VJNT, OBC, or SBC category. "
            "Annual family income ≤ ₹1,00,000 for full maintenance scholarship or ≤ ₹8,00,000 for fee waiver."
        ),
        "eligibility_rules": {
            "max_annual_income": 800000,
            "state": "maharashtra",
            "jurisdiction": "state",
            "min_education": "secondary",
            "occupations": ["student"],
            "caste_categories": ["OBC", "VJNT", "SBC"],
            "source_reference": "MahaDBT Social Justice & Bahujan Welfare Dept",
        },
        "required_documents": [
            {"name": "Caste Certificate", "is_mandatory": True, "description": "Caste Certificate from Maharashtra Government"},
            {"name": "Non-Creamy Layer Certificate", "is_mandatory": True, "description": "Valid Non-Creamy Layer certificate for OBC/VJNT/SBC"},
            {"name": "Maharashtra Domicile Certificate", "is_mandatory": True, "description": "Proof of Maharashtra domicile"},
            {"name": "Income Certificate", "is_mandatory": True, "description": "Current income certificate from Tehsildar"},
            {"name": "College Bonafide & Fee Structure", "is_mandatory": True, "description": "Proof of college enrollment in Maharashtra"},
            {"name": "Aadhaar Card", "is_mandatory": True, "description": "Linked with bank account"},
        ],
        "optional_documents": [],
        "application_procedure": (
            "1. Register on mahadbt.maharashtra.gov.in\n"
            "2. Select Other Backward Bahujan Welfare Department\n"
            "3. Complete verification with Aadhaar-linked phone\n"
            "4. Upload Caste, Non-Creamy Layer, and Income certificates"
        ),
        "official_portal_url": "https://mahadbt.maharashtra.gov.in",
        "official_source_url": "https://mahadbt.maharashtra.gov.in",
        "source_title": "MahaDBT - VJNT, OBC, SBC Scholarship",
        "last_verified_date": datetime(2024, 11, 15, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },

    # ─────────────────── MAHARASHTRA WOMEN & CHILD WELFARE ───────────────────
    {
        "id": "MAHA-LADKI-BAHIN",
        "scheme_name": "Mukhyamantri Majhi Ladki Bahin Yojana (Maharashtra)",
        "scheme_name_mr": "मुख्यमंत्री माझी लाडकी बहीण योजना (महाराष्ट्र)",
        "department": "Women & Child Development Department, Government of Maharashtra",
        "administering_authority": "District Women & Child Development Office, Maharashtra",
        "category": "women_empowerment",
        "jurisdiction": "state",
        "applicable_state": "maharashtra",
        "target_beneficiaries": ["women", "female", "low_income"],
        "description": (
            "Flagship financial empowerment initiative of the Government of Maharashtra providing direct monthly "
            "financial assistance of ₹1,500 to women residents of Maharashtra to enhance economic independence and health nutrition."
        ),
        "benefits": "₹1,500 per month (₹18,000 per year) transferred directly into the beneficiary's Aadhaar-linked bank account",
        "benefit_amount": 18000,
        "benefit_amount_verified": True,
        "eligibility_summary": (
            "Resident woman of Maharashtra aged between 21 and 65 years. Married, widowed, divorced, abandoned or destitute women. "
            "Combined annual family income must not exceed ₹2,50,000. Family must not be income tax payers or possess four-wheeler vehicles."
        ),
        "eligibility_rules": {
            "gender": "female",
            "state": "maharashtra",
            "jurisdiction": "state",
            "min_age": 21,
            "max_age": 65,
            "max_annual_income": 250000,
            "source_reference": "Government Resolution (GR) No. WCD-2024, Govt of Maharashtra",
        },
        "required_documents": [
            {"name": "Maharashtra Domicile Certificate / Yellow/Orange Ration Card", "is_mandatory": True, "description": "Proof of 15 years domicile in Maharashtra or valid Ration Card"},
            {"name": "Aadhaar Card", "is_mandatory": True, "description": "Mandatory for Aadhaar-based DBT payment"},
            {"name": "Income Certificate (≤ ₹2,50,000) or Yellow/Orange Ration Card", "is_mandatory": True, "description": "Income proof from Tehsildar or valid ration card"},
            {"name": "Bank Passbook", "is_mandatory": True, "description": "Bank account in applicant woman's name linked to Aadhaar"},
            {"name": "Hamipatra (Self-Declaration Form)", "is_mandatory": True, "description": "Self-declaration of family income and conditions"},
        ],
        "optional_documents": [
            {"name": "Voter ID Card", "is_mandatory": False, "description": "Address proof"},
        ],
        "application_procedure": (
            "1. Apply online through official portal ladkibahin.maharashtra.gov.in or Nari Shakti Doot App\n"
            "2. Offline applications accepted at Anganwadi Centres, Gram Panchayat, and Setu Suvidha Kendra\n"
            "3. Verification by Anganwadi Sevika / Ward Committee\n"
            "4. Approved beneficiaries receive monthly DBT of ₹1,500"
        ),
        "official_portal_url": "https://ladkibahin.maharashtra.gov.in",
        "official_source_url": "https://maharashtra.gov.in",
        "source_title": "Majhi Ladki Bahin Yojana - Govt of Maharashtra",
        "last_verified_date": datetime(2024, 11, 20, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },

    # ─────────────────── MAHARASHTRA AGRICULTURE ───────────────────
    {
        "id": "MAHA-NAMO-SHETKARI",
        "scheme_name": "Namo Shetkari Mahasanman Nidhi Yojana (Maharashtra)",
        "scheme_name_mr": "नमो शेतकरी महासन्मान निधी योजना",
        "department": "Agriculture Department, Government of Maharashtra",
        "administering_authority": "Commissionerate of Agriculture, Maharashtra",
        "category": "agriculture",
        "jurisdiction": "state",
        "applicable_state": "maharashtra",
        "target_beneficiaries": ["farmer", "landholder"],
        "description": (
            "Maharashtra state farmer support initiative that supplements the central PM-KISAN scheme by providing "
            "an additional ₹6,00,000 per year in three installments of ₹2,000 to eligible farmer families in Maharashtra, "
            "bringing total annual farmer income support to ₹12,000."
        ),
        "benefits": "₹6,000 per year (in 3 equal installments of ₹2,000) directly into Aadhaar-linked bank accounts",
        "benefit_amount": 6000,
        "benefit_amount_verified": True,
        "eligibility_summary": (
            "Landholding farmers in Maharashtra who are approved beneficiaries of PM-KISAN. "
            "Must possess cultivable land holding documented in 7/12 extract and verified e-KYC."
        ),
        "eligibility_rules": {
            "state": "maharashtra",
            "jurisdiction": "state",
            "occupations": ["farmer"],
            "source_reference": "Agriculture Department GR, Govt of Maharashtra",
        },
        "required_documents": [
            {"name": "PM-KISAN Registration ID", "is_mandatory": True, "description": "Active beneficiary under PM-KISAN scheme"},
            {"name": "Land Records / 7-12 Extract (Maharashtra)", "is_mandatory": True, "description": "Verification of cultivable agricultural land in Maharashtra"},
            {"name": "Aadhaar Card", "is_mandatory": True, "description": "Aadhaar with completed e-KYC"},
            {"name": "Aadhaar-seeded Bank Account", "is_mandatory": True, "description": "Bank account linked with NPCI mapper"},
        ],
        "optional_documents": [],
        "application_procedure": (
            "1. Eligible farmers already registered in PM-KISAN in Maharashtra are onboarded automatically\n"
            "2. Complete eKYC on the PM-KISAN portal\n"
            "3. State Agriculture Department verifies 7/12 land records\n"
            "4. Installments credited sequentially in parallel with PM-KISAN transfers"
        ),
        "official_portal_url": "https://krishi.maharashtra.gov.in",
        "official_source_url": "https://krishi.maharashtra.gov.in",
        "source_title": "Maharashtra Agriculture Department",
        "last_verified_date": datetime(2024, 11, 10, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },

    # ─────────────────── MAHARASHTRA HEALTHCARE ───────────────────
    {
        "id": "MAHA-MJPJAY-HEALTH",
        "scheme_name": "Mahatma Jyotirao Phule Jan Arogya Yojana (MJPJAY - Maharashtra)",
        "scheme_name_mr": "महात्मा ज्योतिराव फुले जन आरोग्य योजना (महाराष्ट्र)",
        "department": "Public Health Department, Government of Maharashtra",
        "administering_authority": "State Health Assurance Society (SHAS), Maharashtra",
        "category": "healthcare",
        "jurisdiction": "state",
        "applicable_state": "maharashtra",
        "target_beneficiaries": ["all_families", "BPL", "low_income", "farmers"],
        "description": (
            "Universal health insurance scheme for all ration-card holder families in Maharashtra. "
            "Provides cashless secondary and tertiary hospitalization cover up to ₹5,00,000 per family per year "
            "for 1,356 medical and surgical procedures across empanelled public and private hospitals."
        ),
        "benefits": "Cashless hospitalization coverage up to ₹5,00,000 per family per year across 1,300+ medical procedures",
        "benefit_amount": 500000,
        "benefit_amount_verified": True,
        "eligibility_summary": (
            "Resident family of Maharashtra holding valid Yellow, Orange, or White Ration card, or Annapurna/Antyodaya card. "
            "Extended universally to all citizens of Maharashtra under expanded state health guidelines."
        ),
        "eligibility_rules": {
            "state": "maharashtra",
            "jurisdiction": "state",
            "source_reference": "State Health Assurance Society, MJPJAY Official Guidelines",
        },
        "required_documents": [
            {"name": "Valid Maharashtra Ration Card", "is_mandatory": True, "description": "Yellow, Orange, or White Ration Card issued in Maharashtra"},
            {"name": "Aadhaar Card / Voter ID", "is_mandatory": True, "description": "Identity proof for all family members receiving care"},
        ],
        "optional_documents": [],
        "application_procedure": (
            "1. Visit any empanelled hospital (Network Hospital) in Maharashtra\n"
            "2. Meet the Arogyamitra at the dedicated MJPJAY helpdesk\n"
            "3. Present Ration card and Aadhaar card for immediate beneficiary validation\n"
            "4. Cashless pre-authorization obtained online by the hospital\n"
            "5. Treatment, surgery, and discharge medicine provided completely cashless"
        ),
        "official_portal_url": "https://www.jeevandayee.gov.in",
        "official_source_url": "https://arogya.maharashtra.gov.in",
        "source_title": "Mahatma Jyotirao Phule Jan Arogya Yojana (MJPJAY)",
        "last_verified_date": datetime(2024, 11, 15, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },

    # ─────────────────── CENTRAL SCHOLARSHIP & EDUCATION ───────────────────
    {
        "id": "NSP-POST-MAT-SC-ST",
        "scheme_name": "National Scholarship Portal - Post Matric Scholarship (SC/ST)",
        "department": "Ministry of Social Justice & Empowerment / Ministry of Tribal Affairs",
        "administering_authority": "Social Justice & Special Assistance Department, Maharashtra",
        "category": "education",
        "jurisdiction": "central",
        "applicable_state": "all",
        "target_beneficiaries": ["student", "SC", "ST"],
        "description": (
            "Post-matric scholarship for SC and ST students in Maharashtra to support higher education "
            "beyond Class 10. Covers tuition fees, maintenance allowance and exam fees."
        ),
        "benefits": "100% Tuition fee reimbursement + maintenance allowance as per central and state norms",
        "benefit_amount": None,
        "benefit_amount_verified": False,
        "eligibility_summary": (
            "SC or ST category student studying in post-matric course in Maharashtra. "
            "Annual family income ≤ ₹2,50,000. Domicile of Maharashtra."
        ),
        "eligibility_rules": {
            "max_annual_income": 250000,
            "caste_categories": ["SC", "ST"],
            "min_education": "secondary",
            "occupations": ["student"],
            "source_reference": "NSP & MahaDBT guidelines",
        },
        "required_documents": [
            {"name": "Caste Certificate", "is_mandatory": True, "description": "SC/ST certificate from competent authority in Maharashtra"},
            {"name": "Caste Validity Certificate", "is_mandatory": True, "description": "Mandatory for degree professional courses in Maharashtra"},
            {"name": "Income Certificate", "is_mandatory": True, "description": "Family income ≤ ₹2,50,000 from Tehsildar"},
            {"name": "College Admission Allotment Letter", "is_mandatory": True, "description": "Enrollment proof"},
            {"name": "Aadhaar Card", "is_mandatory": True, "description": "Linked with bank account"},
        ],
        "optional_documents": [],
        "application_procedure": (
            "1. Apply via MahaDBT portal (mahadbt.maharashtra.gov.in) or NSP (scholarships.gov.in)\n"
            "2. Select Social Justice & Special Assistance Department\n"
            "3. Upload Caste Validity and Income Certificate\n"
            "4. Fee reimbursed directly to institute and student account"
        ),
        "official_portal_url": "https://mahadbt.maharashtra.gov.in",
        "official_source_url": "https://scholarships.gov.in",
        "source_title": "Post Matric SC/ST Scholarship",
        "last_verified_date": datetime(2024, 11, 1, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },
    {
        "id": "CENTRAL-SECTOR-SCHOLARSHIP",
        "scheme_name": "Central Sector Scheme of Scholarships for College and University Students",
        "department": "Ministry of Education, Government of India",
        "administering_authority": "Maharashtra State Board of Secondary & Higher Secondary Education (MSBSHSE) / NSP",
        "category": "education",
        "jurisdiction": "central",
        "applicable_state": "all",
        "target_beneficiaries": ["student", "meritorious"],
        "description": (
            "Merit-cum-means scholarship for Maharashtra students who scored above 80th percentile in Maharashtra HSC Board "
            "or CBSE/ICSE exams and have family income below ₹4,50,000 (updated guideline)."
        ),
        "benefits": "₹12,000/year for undergraduate (1st to 3rd year) and ₹20,000/year for postgraduate courses",
        "benefit_amount": 12000,
        "benefit_amount_verified": True,
        "eligibility_summary": (
            "Above 80th percentile in relevant stream in Class 12 board exam. "
            "Annual family income < ₹4,50,000. Pursuing regular degree course."
        ),
        "eligibility_rules": {
            "max_annual_income": 450000,
            "min_education": "higher_secondary",
            "occupations": ["student"],
            "max_age": 25,
            "source_reference": "Ministry of Education CSSS guidelines",
        },
        "required_documents": [
            {"name": "Class 12 (HSC) Marksheet", "is_mandatory": True, "description": "Marksheet showing 80th percentile cutoff"},
            {"name": "Income Certificate", "is_mandatory": True, "description": "Annual family income certificate"},
            {"name": "College Bonafide Certificate", "is_mandatory": True, "description": "Proof of regular undergraduate enrollment"},
            {"name": "Aadhaar Card", "is_mandatory": True, "description": "Aadhaar linked to bank"},
        ],
        "optional_documents": [],
        "application_procedure": (
            "1. Apply online via National Scholarship Portal (scholarships.gov.in)\n"
            "2. State board verifies percentile ranking\n"
            "3. College verifies regular enrollment\n"
            "4. Direct benefit transfer into student account"
        ),
        "official_portal_url": "https://scholarships.gov.in",
        "official_source_url": "https://scholarships.gov.in",
        "source_title": "Central Sector Scholarship - Ministry of Education",
        "last_verified_date": datetime(2024, 11, 1, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },

    # ─────────────────── CENTRAL AGRICULTURE & SOCIAL SECURITY ───────────────────
    {
        "id": "PM-KISAN",
        "scheme_name": "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)",
        "department": "Ministry of Agriculture & Farmers' Welfare",
        "administering_authority": "Agriculture Department, Government of Maharashtra",
        "category": "agriculture",
        "jurisdiction": "central",
        "applicable_state": "all",
        "target_beneficiaries": ["farmer"],
        "description": (
            "Direct income support scheme providing ₹6,000 per year in three equal installments "
            "to farmer families owning cultivable land in Maharashtra."
        ),
        "benefits": "₹6,000 per year (₹2,000 × 3 installments) directly to bank account",
        "benefit_amount": 6000,
        "benefit_amount_verified": True,
        "eligibility_summary": (
            "Farmer family owning cultivable land verified in Maharashtra 7/12 land records. "
            "Excludes institutional landholders and income tax payers."
        ),
        "eligibility_rules": {
            "occupations": ["farmer"],
            "source_reference": "PM-KISAN scheme guidelines",
        },
        "required_documents": [
            {"name": "Land Records / 7-12 Extract", "is_mandatory": True, "description": "Land holding record in Maharashtra"},
            {"name": "Aadhaar Card", "is_mandatory": True, "description": "Mandatory eKYC verification"},
            {"name": "Bank Passbook", "is_mandatory": True, "description": "Aadhaar-seeded bank account"},
        ],
        "optional_documents": [],
        "application_procedure": (
            "1. Apply at pmkisan.gov.in or Common Service Centre (CSC) in Maharashtra\n"
            "2. Talathi / Tehsildar verifies land ownership on Mahabhulekh\n"
            "3. Complete biometric/OTP e-KYC\n"
            "4. Installments credited directly"
        ),
        "official_portal_url": "https://pmkisan.gov.in",
        "official_source_url": "https://pmkisan.gov.in",
        "source_title": "PM-KISAN Official Portal",
        "last_verified_date": datetime(2024, 11, 1, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },
    {
        "id": "PMKVY",
        "scheme_name": "Pradhan Mantri Kaushal Vikas Yojana (PMKVY - Maharashtra)",
        "department": "Ministry of Skill Development & Entrepreneurship",
        "administering_authority": "Maharashtra State Innovation Society (MSInS) / NSDC",
        "category": "skill_development",
        "jurisdiction": "central",
        "applicable_state": "all",
        "target_beneficiaries": ["unemployed", "student", "youth"],
        "description": (
            "Skill training and certification for youth in Maharashtra to prepare for industry employment "
            "and entrepreneurship across tech, manufacturing, healthcare and retail sectors."
        ),
        "benefits": "Free skill training, government certification and placement assistance",
        "benefit_amount": None,
        "benefit_amount_verified": False,
        "eligibility_summary": "Indian citizen residing in Maharashtra, aged 15–45 years. School or college dropouts and job seekers.",
        "eligibility_rules": {
            "min_age": 15,
            "max_age": 45,
            "occupations": ["unemployed", "student", "other"],
            "source_reference": "PMKVY guidelines",
        },
        "required_documents": [
            {"name": "Aadhaar Card", "is_mandatory": True, "description": "Identity and address proof"},
            {"name": "Educational Certificates", "is_mandatory": True, "description": "School/college marksheet"},
            {"name": "Bank Account Details", "is_mandatory": True, "description": "Passbook"},
        ],
        "optional_documents": [],
        "application_procedure": (
            "1. Locate training center on pmkvyofficial.org or Skill India portal\n"
            "2. Enroll in chosen course\n"
            "3. Undergo certified training and exam"
        ),
        "official_portal_url": "https://pmkvyofficial.org",
        "official_source_url": "https://pmkvyofficial.org",
        "source_title": "PMKVY Official Portal",
        "last_verified_date": datetime(2024, 11, 1, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },
    {
        "id": "PMAY-G",
        "scheme_name": "Pradhan Mantri Awaas Yojana - Gramin (PMAY-G Maharashtra)",
        "department": "Rural Development Department, Government of Maharashtra",
        "administering_authority": "Zilla Parishad / Gram Panchayat, Maharashtra",
        "category": "housing",
        "jurisdiction": "central",
        "applicable_state": "all",
        "target_beneficiaries": ["BPL", "rural", "SC", "ST", "homeless"],
        "description": (
            "Financial assistance to houseless and rural families in Maharashtra living in kutcha houses "
            "to construct durable pucca houses with basic amenities."
        ),
        "benefits": "₹1,20,000 for house construction + ₹12,000 for toilet under Swachh Bharat Mission + 90 days MGNREGA wages",
        "benefit_amount": 120000,
        "benefit_amount_verified": True,
        "eligibility_summary": "Rural houseless families listed in SECC or Awaas+ list approved by Gram Sabha in Maharashtra.",
        "eligibility_rules": {
            "requires_bpl": True,
            "source_reference": "Rural Development Dept, Govt of Maharashtra",
        },
        "required_documents": [
            {"name": "Awaas+ / SECC Registration ID", "is_mandatory": True, "description": "Gram Panchayat verification"},
            {"name": "Aadhaar Card", "is_mandatory": True, "description": "Identity verification"},
            {"name": "Bank Passbook", "is_mandatory": True, "description": "Aadhaar-linked account"},
            {"name": "MGNREGA Job Card", "is_mandatory": False, "description": "For wage component"},
        ],
        "optional_documents": [],
        "application_procedure": (
            "1. Verified by Gram Sabha and Gram Sevak in Maharashtra\n"
            "2. Sanctioned by Block Development Officer (BDO)\n"
            "3. Direct installment release via DBT upon geotagged foundation, plinth, and lintel completion"
        ),
        "official_portal_url": "https://pmayg.nic.in",
        "official_source_url": "https://rdd.maharashtra.gov.in",
        "source_title": "PMAY-G Maharashtra Rural Development",
        "last_verified_date": datetime(2024, 11, 1, tzinfo=timezone.utc),
        "verification_status": "VERIFIED",
        "deadline_verified": False,
        "application_deadline": None,
    },
]

SCHEME_LOOKUP = {s["id"]: s for s in SEED_SCHEMES}
