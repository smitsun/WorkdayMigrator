# Workday Data Migration & Reconciliation Engine

A production-ready Python-based data migration pipeline and interactive QA dashboard designed for mapping, validating, and converting legacy HR employee data into Workday-compatible Enterprise Interface Builder (EIB) spreadsheets.

This project simulates a real-world Mergers & Acquisitions (M&A) data integration scenario, implementing automated pre-load validation checks, schema transformation rules, and detailed reconciliation reports.

## Platform Features

1. **Multi-Format Data Ingestion**: Standardizes and reads raw legacy data from CSV and Excel spreadsheets using Pandas.
2. **Pre-Load Data Validation (QA checks)**: Validates dataset completeness (required fields), field formatting (regex for emails/phones), duplicate IDs, and custom business rules (e.g., age-at-hire limits, salary range validations) to isolate clean vs. quarantined data.
3. **Data Transformation & Value Mapping**: Standardizes dates to `YYYY-MM-DD`, converts gender abbreviations, maps country codes to ISO 3-letter representations, and aligns legacy department labels with Workday Organization codes.
4. **Workday EIB Spreadsheet Loader**: Automates the compilation of styled Excel upload worksheets matching Workday’s target schemas, and exports API-ready JSON payloads.
5. **Reconciliation & Audit Trail Logging**: Generates detailed record count metrics (Input vs. Valid vs. Quarantined) and compiles a comprehensive static HTML Audit Report showing exactly what changes were applied.
6. **Responsive Web Dashboard**: A dark-themed web control panel (built with Flask, vanilla CSS, and modern JS) featuring an interactive schema mapping manager, live metrics cards, Chart.js diagnostics, quarantine details, and file download portals.

## Project Structure

```
├── data/
│   ├── uploads/                  # Ingested legacy rosters (quarantined)
│   ├── outputs/                  # Generated EIB files & Reconciliation reports
│   ├── legacy_employees.csv      # Sample mock legacy data
│   └── workday_eib_template.xlsx  # Styled Workday EIB spreadsheet template
├── src/
│   ├── config/
│   │   └── mappings.json         # Active schema mappings & validation configs
│   └── core/
│       ├── extractor.py          # Data extraction and cleanups
│       ├── validator.py          # Pre-load compliance and schema validations
│       ├── transformer.py        # Date formats & value mappings
│       ├── loader.py             # Compiles Workday EIB Excel workbooks
│       ├── reconciliation.py     # Generates counts summary & HTML change logs
│       └── generate_mock_data.py # Mock dataset builder
├── templates/
│   └── index.html                # Web dashboard layout
├── static/
│   ├── css/
│   │   └── styles.css            # Custom CSS themes & glassmorphism components
│   └── js/
│       └── main.js               # Event handling & Chart.js rendering
├── tests/
│   └── test_pipeline.py          # Automated pipeline verification suite
├── app.py                        # Web application Flask backend server
├── requirements.txt              # Core python package requirements
└── README.md                     # Platform documentation (this file)
```

## Installation & Setup

### Prerequisites
- Python 3.10, 3.11, or 3.12

### 1. Create a Virtual Environment and Install Dependencies
Open your terminal in this directory (`c:\Projects\Datamigration`) and run:
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows Powershell:
.\venv\Scripts\Activate.ps1
# On Windows CMD:
.\venv\Scripts\activate.bat
# On macOS/Linux:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 2. Generate Initial Mock Data
Build the mock datasets containing intentional schema and format issues:
```bash
python src/core/generate_mock_data.py
```

### 3. Run the Unit Tests
Execute the unit tests to confirm the backend pipeline is functioning correctly:
```bash
python -m unittest discover -s tests
```

### 4. Run the Live Web Dashboard
Launch the Flask development server:
```bash
python app.py
```
Open **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your web browser.
- Select the **Load Mock Acquisition Data** button.
- Review your mapping configurations.
- Click **Run Migration Engine** to process, reconcile, and download the EIB files and reconciliation HTML reports.
