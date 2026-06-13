# SMIT
**Senior ETL QA Engineer & Data Migration Specialist**  
*Hyderabad, India* | [Smit's Portfolio (Workspace)](file:///c:/Projects/Datamigration)

---

## PROFESSIONAL SUMMARY
Results-driven ETL QA Engineer and Data Conversion Specialist with a strong background in validating source-to-target data migration, writing complex SQL queries, and performing end-to-end data reconciliation. Experienced in the healthcare domain handling clinical datasets and HL7 data processing. Adept at Python data manipulation, pandas processing, and creating automated pipelines. Transitioning to a **Workday Data Migration, Conversion and Mapping Analyst** role, combining rigorous QA methodologies with Workday HCM People Data Model constraints, EIB bulk load preparation, and automated audit trail reconciliations.

---

## AREAS OF EXPERTISE
* **SQL & Data Analysis**: Complex Joins, Window Functions, Group By, Subqueries, CTEs, Aggregations, Row_Number(), Data Quality & Root-Cause Investigation.
* **ETL & Data Migration**: Source-to-Target Verification, Transformation Logic Validation, Data Integrity & Quality Checks, Schema Mapping, Exception/Quarantine Logs.
* **Workday HCM Integration**: Workday HCM Worker EIB Preparation, Field mapping config, CSV/Excel translation, XML/JSON Web Service payloads.
* **Testing & QA Methodologies**: Functional Testing, Data Regression Testing, Defect Tracking (Jira), Exit QA Documentation, Release Validation, UAT Support.
* **Programming & Tools**: Python (Pandas, Openpyxl, Flask, FastAPI), SQLite, Streamlit, Docker, Git, Excel (VLookups, Macros, Pivot Tables), Firebase.
* **Domain Knowledge**: Healthcare (Clinical data, Immunization registers, HL7 exposure, M&A HR data mapping).

---

## TECHNICAL PROJECTS

### 1. Workday Data Migration, Conversion & Mapping Pipeline
*Lead Developer & Architect* | [Project Workspace](file:///c:/Projects/Datamigration)
* Developed a Python/Pandas data migration pipeline simulating an M&A (Mergers & Acquisitions) legacy database integration into the Workday HCM People Data Model.
* Built a **Validator Module** implementing schema validation rules, regex format checks (emails/phones), duplicate checking, and business logic (age restrictions, salary range bounds) to split records into valid and quarantined datasets.
* Implemented a **Transformer Module** handling source-to-target field mapping, date standardization to YYYY-MM-DD, gender value translations, and lookup dictionaries mapping legacy departments to Workday Organizations.
* Programmed a **Loader Module** utilizing `openpyxl` to auto-compile and style standard Workday EIB (Enterprise Interface Builder) upload spreadsheets, and export Web Service-compliant JSON integration payloads.
* Developed a **Reconciliation & Audit Engine** generating detailed count reconciliations (Source vs. Converted vs. Quarantined) and compiling a comprehensive HTML Audit Change Log to establish automated exit QA evidence.
* Engineered a web-based responsive dark-mode control panel using a Flask backend and modern CSS/JS frontend showing interactive mappings, data quality charts, quarantined record logs, and download links.

### 2. Customer Churn Prediction Platform
*Machine Learning & Full-Stack Engineer* | [Project Workspace](file:///C:/Projects/1)
* Developed an end-to-end production-grade machine learning platform for customer churn prediction and business analytics.
* Built a multi-source data ingestion engine that extracts and merges customer demographics from CSV files with service details stored in a SQLite database.
* Engineered a robust preprocessing pipeline using scikit-learn for handling missing values, scaling numeric columns, and one-hot encoding categorical variables, serialized using joblib.
* Trained and compared classification models (Logistic Regression, Random Forest, XGBoost), evaluating accuracy, precision, recall, and ROC-AUC, saving the best classifier for inference.
* Designed a RESTful API backend using FastAPI to expose high-throughput classification (/predict) and health monitoring endpoints.
* Developed an interactive business analytics dashboard using Streamlit to display high-level KPIs, predictive insight charts, and individual customer churn risk scores.
* Containerized the entire architecture using Docker and Docker Compose to orchestrate FastAPI and Streamlit services seamlessly.

### 3. Shifa Healthcare Education Monorepo
*Full-Stack Mobile & Backend Developer* | [Project Workspace](file:///C:/Projects/shifa)
* Developed a cross-platform healthcare education monorepo containing a medical student mobile app and an administrative control panel.
* Built a mobile application using Flutter for Android/iOS with video lecture playback, streak tracking, bookmarks, note-taking, search, and offline compatibility.
* Created an administrative dashboard using React to manage subjects, chapters, and video lectures.
* Implemented a secure Firebase backend, designing schemas in Cloud Firestore, setting up Authentication, and defining granular Firestore and Storage security rules for access control.

---

## PROFESSIONAL EXPERIENCE

### ETL QA Engineer / Data Conversion QA Specialist
*Healthcare/Clinical Data Solutions* | *2023 – Present*
* **ETL Testing & Validation**: Perform ETL testing and data conversion validation for healthcare/clinical accounts, verifying source-to-target migration and conversion accuracy.
* **SQL Querying & Reconciliation**: Write and execute complex SQL queries for data validation, count reconciliations, and identifying record mismatches across systems.
* **Transformation Rule Analysis**: Analyze transformation logic and business rules to verify data integrity during migration and conversion projects.
* **Discrepancy Investigation**: Investigate data discrepancies (missing, blank, or incorrectly mapped values) and coordinate issue resolution with developers and analysts.
* **Clinical Records Audit**: Validate mapped codes, clinical data, immunization records, and HL7-related healthcare data processing.
* **Documentation & Audit**: Execute exit QA activities and document detailed findings, logging defects in Jira and maintaining test evidence for production readiness.
* **Collaboration**: Cooperate across functional teams to ensure clinical accounts progress without data discrepancies within strict project timelines.

---

## EDUCATION
* **Bachelor of Technology / Bachelor of Science** in Information Systems, Computer Science, or equivalent.

---

## PROFESSIONAL STRENGTHS
* High attention to detail with a data-quality focused mindset.
* Strong analytical, problem-solving, and root-cause investigation skills.
* Ability to follow complex operating procedures and document processes consistently.
* Collaborative mindset with experience working in Agile team environments.
