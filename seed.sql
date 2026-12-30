-- Sample data for Sample College of Engineering (Fictional - for demonstration only)
-- Every seeded record is clearly marked as sample data (is_sample = 1).

PRAGMA foreign_keys = ON;

-- Departments (4 sample departments)
INSERT OR IGNORE INTO departments (name, code, hod_name, description, is_sample) VALUES
('Computer Science and Engineering', 'CSE', 'Dr. Sample Arun Kumar', '[Sample Data] Covers programming, algorithms, AI/ML, databases, cloud computing, and software engineering with modern labs.', 1),
('Electronics and Communication Engineering', 'ECE', 'Dr. Sample Meera Nair', '[Sample Data] Focuses on embedded systems, VLSI, signal processing, IoT, and wireless communication.', 1),
('Mechanical Engineering', 'MECH', 'Dr. Sample Rajesh Verma', '[Sample Data] Deals with thermodynamics, CAD/CAM, robotics, manufacturing processes, and automotive engineering.', 1),
('Civil Engineering', 'CIVIL', 'Dr. Sample Kavitha Devi', '[Sample Data] Covers structural engineering, surveying, geotechnical studies, transportation, and sustainable construction.', 1);

-- Courses (6 sample courses)
INSERT OR IGNORE INTO courses (department_id, name, degree_level, duration_years, intake, eligibility, description, is_sample) VALUES
((SELECT id FROM departments WHERE code = 'CSE'), 'B.E. Computer Science and Engineering', 'UG', 4, 120, 'Passed 10+2 (HSC) with Physics, Chemistry, and Mathematics with minimum 50% aggregate (45% for reserved categories). [Sample Data]', '[Sample Data] Four-year undergraduate program covering full-stack development, AI, cybersecurity, and data science.', 1),
((SELECT id FROM departments WHERE code = 'CSE'), 'B.Tech. Artificial Intelligence and Data Science', 'UG', 4, 60, 'Passed 10+2 (HSC) with Physics, Chemistry, and Mathematics with minimum 50% aggregate. [Sample Data]', '[Sample Data] Four-year undergraduate program focused on machine learning, deep learning, NLP, and big data analytics.', 1),
((SELECT id FROM departments WHERE code = 'CSE'), 'M.E. Computer Science and Engineering', 'PG', 2, 18, 'B.E./B.Tech. in CSE, IT, or related branch with minimum 55% aggregate and valid entrance score. [Sample Data]', '[Sample Data] Two-year postgraduate research-oriented program in advanced algorithms, AI, and distributed systems.', 1),
((SELECT id FROM departments WHERE code = 'ECE'), 'B.E. Electronics and Communication Engineering', 'UG', 4, 120, 'Passed 10+2 (HSC) with Physics, Chemistry, and Mathematics with minimum 50% aggregate. [Sample Data]', '[Sample Data] Four-year undergraduate program in electronics, communication networks, VLSI, and IoT systems.', 1),
((SELECT id FROM departments WHERE code = 'MECH'), 'B.E. Mechanical Engineering', 'UG', 4, 60, 'Passed 10+2 (HSC) with Physics, Chemistry, and Mathematics with minimum 50% aggregate. [Sample Data]', '[Sample Data] Four-year undergraduate program in design, thermal engineering, robotics, and manufacturing.', 1),
((SELECT id FROM departments WHERE code = 'CIVIL'), 'B.E. Civil Engineering', 'UG', 4, 60, 'Passed 10+2 (HSC) with Physics, Chemistry, and Mathematics with minimum 50% aggregate. [Sample Data]', '[Sample Data] Four-year undergraduate program in structural design, construction management, and environmental engineering.', 1);

-- Fee details (sample annual fees in INR)
INSERT OR IGNORE INTO fee_details (course_id, academic_year, tuition_fee, exam_fee, other_fees, total_fee, notes, is_sample) VALUES
((SELECT id FROM courses WHERE name = 'B.E. Computer Science and Engineering'), '2026-2027', 65000, 3500, 11500, 80000, '[Sample Data] Annual fee payable in two semester instalments. Excludes hostel and transport.', 1),
((SELECT id FROM courses WHERE name = 'B.Tech. Artificial Intelligence and Data Science'), '2026-2027', 70000, 3500, 11500, 85000, '[Sample Data] Annual fee including AI lab access. Excludes hostel and transport.', 1),
((SELECT id FROM courses WHERE name = 'M.E. Computer Science and Engineering'), '2026-2027', 55000, 4000, 9000, 68000, '[Sample Data] Annual postgraduate fee.', 1),
((SELECT id FROM courses WHERE name = 'B.E. Electronics and Communication Engineering'), '2026-2027', 60000, 3500, 11500, 75000, '[Sample Data] Annual fee payable per academic year. Excludes hostel and transport.', 1),
((SELECT id FROM courses WHERE name = 'B.E. Mechanical Engineering'), '2026-2027', 55000, 3500, 11500, 70000, '[Sample Data] Annual fee payable per academic year. Excludes hostel and transport.', 1),
((SELECT id FROM courses WHERE name = 'B.E. Civil Engineering'), '2026-2027', 52000, 3500, 11500, 67000, '[Sample Data] Annual fee payable per academic year. Excludes hostel and transport.', 1);

-- Scholarships
INSERT OR IGNORE INTO scholarships (name, eligibility, amount, application_process, deadline, is_sample) VALUES
('Merit Excellence Scholarship', 'Students scoring 90% and above in 10+2 (PCM) or maintaining CGPA 8.5+. [Sample Data]', 'Up to 50% tuition fee waiver per year', 'Submit scholarship form with mark sheets at the Admissions Office during enrolment. [Sample Data]', 'August 31, 2026', 1),
('First Graduate Tuition Concession', 'First graduate in the family admitted through state counselling. [Sample Data]', 'INR 25,000 tuition fee waiver per year', 'Apply with First Graduate Certificate issued by the local revenue authority. [Sample Data]', 'September 15, 2026', 1),
('Sports Achiever Grant', 'State or national level medalists in recognized sports. [Sample Data]', 'Up to 100% tuition fee waiver (subject to committee review)', 'Submit sports certificates to the Physical Education department during admission. [Sample Data]', 'August 20, 2026', 1);

-- Hostel info
INSERT OR IGNORE INTO hostel_info (hostel_type, room_types, annual_fee, mess_fee_per_month, facilities, rules, warden_contact, is_sample) VALUES
('Boys', '2-sharing and 3-sharing non-AC; limited 2-sharing AC rooms', 45000, 4000, 'Wi-Fi, 24/7 water supply, study hall, gym, indoor games, CCTV security, backup power. [Sample Data]', 'Entry curfew 9:00 PM; ragging strictly prohibited; visitor hours 4:00 PM to 6:30 PM. [Sample Data]', 'boys-hostel@samplecollege.example | +91-000-000-0101', 1),
('Girls', '2-sharing and 3-sharing non-AC; limited 2-sharing AC rooms', 45000, 4000, 'Wi-Fi, 24/7 water supply, reading room, shuttle to academic block, 24/7 female warden, CCTV. [Sample Data]', 'Entry curfew 8:30 PM; prior parental approval required for weekend outpass. [Sample Data]', 'girls-hostel@samplecollege.example | +91-000-000-0102', 1);

-- Transport routes
INSERT OR IGNORE INTO transport_routes (route_number, route_name, stops, departure_time, annual_fee, is_sample) VALUES
('R1', 'Central Station - Campus', 'Central Station, City Bus Stand, Gandhi Road, Sample College Campus', '07:15 AM', 18000, 1),
('R2', 'North Town - Campus', 'North Town Square, Market Junction, Tech Park, Sample College Campus', '07:20 AM', 20000, 1),
('R3', 'South Suburb - Campus', 'South Suburb Circle, Lake View, Hospital Road, Sample College Campus', '07:10 AM', 22000, 1);

-- Placements
INSERT OR IGNORE INTO placements (academic_year, department_id, placement_percentage, highest_package, average_package, top_recruiters, notes, is_sample) VALUES
('2025-2026', (SELECT id FROM departments WHERE code = 'CSE'), 92.5, 'INR 18 LPA', 'INR 5.8 LPA', 'SampleTech Solutions, CloudByte Corp, InfoWave, DataNest [Sample Data]', '[Sample Data] Includes software and AI/ML campus offers.', 1),
('2025-2026', (SELECT id FROM departments WHERE code = 'ECE'), 86.0, 'INR 14 LPA', 'INR 4.9 LPA', 'ChipCore Systems, SignalLink, ElectroGrid [Sample Data]', '[Sample Data] Core electronics and IT services recruiters.', 1),
('2025-2026', (SELECT id FROM departments WHERE code = 'MECH'), 78.5, 'INR 10 LPA', 'INR 4.2 LPA', 'AutoForge Ltd, TurboMech, BuildWorks [Sample Data]', '[Sample Data] Design, manufacturing, and core engineering offers.', 1),
('2025-2026', (SELECT id FROM departments WHERE code = 'CIVIL'), 74.0, 'INR 8.5 LPA', 'INR 3.9 LPA', 'MetroInfra, Structura Design, GreenBuild [Sample Data]', '[Sample Data] Infrastructure and construction management roles.', 1);

-- College general info
INSERT OR IGNORE INTO college_info (info_key, info_label, info_value, is_sample) VALUES
('college_name', 'College Name', 'Sample College of Engineering', 1),
('tagline', 'Tagline', 'A fictional demonstration college portal for student enquiries.', 1),
('address', 'Campus Address', '123 Sample Academic Avenue, Knowledge Park, Sample City - 600001 (Sample Data)', 1),
('phone', 'Office Phone', '+91-000-000-0000 (Sample Data)', 1),
('admissions_email', 'Admissions Email', 'admissions@samplecollege.example (Sample Data)', 1),
('office_hours', 'Office Hours', 'Monday to Saturday, 9:00 AM to 4:30 PM (Sample Data)', 1),
('admission_dates', 'Admission Window', 'Applications open May 1, 2026; counselling closes August 15, 2026 (Sample Data)', 1);

-- FAQs (16 sample FAQs)
INSERT OR IGNORE INTO faqs (category, question, answer, keywords, is_sample) VALUES
('Admissions', 'How do I apply for admission?', '[Sample Data] You can apply online through the Sample College of Engineering admission portal or visit the Admissions Office with your 10th and 12th mark sheets, transfer certificate, community certificate (if applicable), and passport-size photos.', 'apply admission procedure form portal join enroll', 1),
('Admissions', 'What documents are required for admission?', '[Sample Data] Required documents: 10th & 12th mark sheets, Transfer Certificate (TC), Conduct Certificate, Migration Certificate (for other boards), Aadhaar card copy, 4 passport-size photos, and community/income certificates if applying under reserved categories or scholarships.', 'documents certificates required checklist tc marksheet', 1),
('Admissions', 'What is the admission deadline?', '[Sample Data] Applications for the 2026-2027 academic year open on May 1, 2026 and close on August 15, 2026.', 'deadline last date admission open close 2026', 1),
('Eligibility', 'What is the eligibility for B.E. / B.Tech. courses?', '[Sample Data] Applicants must have passed 10+2 (HSC) with Physics, Chemistry, and Mathematics with a minimum 50% aggregate (45% for reserved categories).', 'eligibility criteria marks percentage 12th hsc pcm', 1),
('Courses', 'Which courses are offered at Sample College of Engineering?', '[Sample Data] We offer 5 UG programs (B.E. CSE, B.Tech. AI & DS, B.E. ECE, B.E. Mechanical, B.E. Civil) and 1 PG program (M.E. Computer Science and Engineering).', 'courses programs degrees ug pg branches offered', 1),
('Courses', 'What is the duration of undergraduate engineering courses?', '[Sample Data] All B.E. and B.Tech. undergraduate programs are 4 years (8 semesters). The M.E. postgraduate program is 2 years (4 semesters).', 'duration years semesters length b.e b.tech m.e', 1),
('Fees', 'Can tuition fees be paid in instalments?', '[Sample Data] Yes, annual tuition fees can be paid in two equal semester instalments before the start of each semester.', 'fees instalment installment semester pay tuition', 1),
('Fees', 'What is the annual fee for B.E. CSE?', '[Sample Data] For 2026-2027, the total annual fee for B.E. Computer Science and Engineering is INR 80,000 (Tuition: INR 65,000, Exam: INR 3,500, Other fees: INR 11,500). Hostel and transport are separate.', 'cse fee fees tuition cost annual computer science', 1),
('Scholarships', 'What scholarships are available?', '[Sample Data] We offer the Merit Excellence Scholarship (up to 50% tuition waiver), First Graduate Tuition Concession (INR 25,000/year), and Sports Achiever Grant (up to 100% tuition waiver).', 'scholarship waiver concession grant merit first graduate sports', 1),
('Hostel', 'Is hostel accommodation available for boys and girls?', '[Sample Data] Yes, separate hostels are available for boys and girls with 2-sharing and 3-sharing rooms. The annual hostel fee is INR 45,000 plus a mess fee of INR 4,000 per month.', 'hostel accommodation boys girls room fee mess', 1),
('Hostel', 'What facilities are provided in the hostel?', '[Sample Data] Hostels include Wi-Fi, 24/7 water supply, study/reading halls, indoor games, CCTV security, and backup power. Girls hostel also has a 24/7 female warden and campus shuttle.', 'hostel facilities wifi gym security laundry', 1),
('Transport', 'Does the college provide bus transport?', '[Sample Data] Yes, college buses operate on 3 sample routes: R1 (Central Station, INR 18,000/year), R2 (North Town, INR 20,000/year), and R3 (South Suburb, INR 22,000/year).', 'transport bus route routes timing fee shuttle', 1),
('Placements', 'How are the campus placements?', '[Sample Data] In 2025-2026, CSE achieved 92.5% placement (highest INR 18 LPA, average INR 5.8 LPA), ECE 86.0%, Mechanical 78.5%, and Civil 74.0%.', 'placement placements job salary package lpa recruiters', 1),
('Internships', 'Do students get internship opportunities?', '[Sample Data] Yes, the Training and Placement Cell coordinates mandatory summer internships after the 6th semester and connects students with partner companies for paid industry internships.', 'internship internships summer training industry', 1),
('Contact', 'What are the college office hours?', '[Sample Data] The college office is open Monday to Saturday, from 9:00 AM to 4:30 PM. You can call +91-000-000-0000 or email admissions@samplecollege.example.', 'contact office hours timing phone email address', 1),
('General', 'Is this real college data?', '[Sample Data] No. Sample College of Engineering is a fictional college created for demonstration. All fees, dates, contacts, and statistics shown here are sample data.', 'sample real fictional demo data', 1);
