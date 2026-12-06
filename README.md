# Workday Data Migration and Reconciliation

A local demo that maps sample HR records from CSV or Excel to a Workday EIB spreadsheet. The validation step flags missing required fields, duplicate IDs, and invalid values before export.

## Try the demo

~~~sh
python -m pip install -r requirements.txt
python app.py
~~~

Open [localhost:5000](http://localhost:5000), select **Load Sample Data**, review the field mappings, and select **Run Validation**. The included sample has 20 records. Eleven pass validation and nine are quarantined.

The dashboard lets you inspect rejected rows and value changes and download the Excel workbook and HTML reconciliation report. The report accounts for the input, accepted, and quarantined records. The demo stops at export.

## Run the tests

~~~sh
python -m unittest discover -s tests
~~~

The tests cover extraction, validation, value mapping, export, and reconciliation. Edit [mappings.json](src/config/mappings.json) to see the source-to-target rules.
