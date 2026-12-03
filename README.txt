FATEEN FCIT | Database stage (DAI313 Section 3 - ISAA)
=====================================================
Scope: FCIT + Greetings + University_Info (includes university vision and mission).
Source: Fateen_FCIT_Source_Dataset.zip (included, extracted unchanged from the master dataset).
Database: isaa.db (prebuilt SQLite database).
Python: 3.10+; standard library only for the builder.

Run: python build_database.py
Or open build_database.ipynb in Jupyter and Run All from this folder.
The builder recreates the database and verifies it before replacing the old file.
The five table definitions follow the lecturer's guide exactly:
courses, locations, contacts, faqs, question_variants.

Source counts: FCIT 75,000; Greetings 2,000; University_Info 100.
Total 77,100 searchable question/answer rows, preserved exactly.
Original test and validation files remain in the source archive; not imported.
Other faculty study plans, admissions, tuition, transfers, and the separate
university rules and facilities sections are excluded. FCIT handbook facilities
are retained. General university information may mention the eight faculties.

Repeated course codes across programs are scope-qualified internally to
satisfy UNIQUE(code); original codes are preserved in course_code_map.csv.
The lecturer's exact-code retrieval needs scope-aware adaptation for these codes.
Course rows include elective slots (internal IDs, not official course codes).
Unknown location/contact fields and last_verified are NULL. Source and review
status are preserved in source_ref, rather than adding columns or tables.
Greetings and other general FAQs use the procedures category.

Validation: exact question/answer multiset round-trip, integrity_check=ok,
foreign_key_check=0. 18,637 questions carry source/derived-graph review flags
under the import rules. This does not establish factual correctness or chatbot
accuracy. No retrieval models, app, FTS or additional tables are included.
See database_report.json and build_log.txt for details.
