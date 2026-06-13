import os
import csv
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

def generate_csv_data(output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Define legacy employees data.
    # Includes standard records, and records with intentional data quality issues to test validation
    headers = [
        "emp_id", "first_name", "last_name", "gender", "date_of_birth", 
        "date_of_hire", "email", "phone", "country", "legacy_dept", 
        "job_title", "salary", "pay_currency", "pay_frequency"
    ]
    
    rows = [
        # 1. Valid Records
        ["EMP001", "John", "Doe", "M", "1985-05-12", "2010-06-01", "john.doe@example.com", "+1-555-0100", "USA", "Cardiology", "Physician", "180000", "USD", "Annual"],
        ["EMP002", "Jane", "Smith", "F", "1990-08-20", "2015-09-15", "jane.smith@example.com", "+1-555-0101", "United States", "Pediatrics", "Nurse Practitioner", "95000", "USD", "Annual"],
        ["EMP003", "Robert", "Johnson", "Male", "1978-11-03", "2005-01-10", "robert.j@example.com", "555-0102", "US", "Administration", "Director", "120000", "USD", "Annual"],
        ["EMP004", "Emily", "Williams", "Female", "1992-03-15", "2018-04-22", "emily.w@example.com", "+1 555-0103", "US", "Oncology", "Research Analyst", "85000", "USD", "Annual"],
        ["EMP005", "Michael", "Brown", "M", "1983-12-25", "2012-07-08", "michael.b@example.com", "555-0104", "Germany", "IT", "Systems Engineer", "75000", "EUR", "Annual"],
        ["EMP006", "Sarah", "Davis", "F", "1988-04-30", "2014-11-01", "sarah.d@example.com", "+49 89 123456", "DE", "Cardiology", "Cardiologist", "195000", "EUR", "Annual"],
        ["EMP007", "David", "Miller", "M", "1975-09-18", "2000-05-05", "david.m@example.com", "+33 1 42 27 78 89", "France", "Administration", "HR Manager", "80000", "EUR", "Annual"],
        ["EMP008", "Jessica", "Wilson", "F", "1995-01-22", "2021-02-15", "jessica.w@example.com", "+91 98765 43210", "India", "IT", "Database Admin", "60000", "INR", "Monthly"],
        ["EMP009", "James", "Moore", "M", "1980-07-14", "2008-10-20", "james.m@example.com", "9876543211", "IN", "Oncology", "Oncologist", "210000", "INR", "Monthly"],
        
        # 2. Validation Failures (Pre-load checks should quarantine or flag these)
        # EMP010: Missing required first_name
        ["EMP010", "", "Taylor", "F", "1991-06-18", "2019-03-10", "taylor@example.com", "555-0105", "USA", "Pediatrics", "Nurse", "70000", "USD", "Annual"],
        # EMP011: Missing required email
        ["EMP011", "William", "Anderson", "M", "1987-10-12", "2016-08-01", "", "555-0106", "USA", "Cardiology", "Technician", "65000", "USD", "Annual"],
        # EMP012: Invalid email format
        ["EMP012", "Richard", "Thomas", "M", "1982-02-28", "2013-12-05", "richard.thomas_at_example.com", "555-0107", "USA", "IT", "Support Specialist", "58000", "USD", "Annual"],
        # EMP013: Invalid DOB format (does not match YYYY-MM-DD)
        ["EMP013", "Charles", "Jackson", "M", "12/25/1984", "2011-05-15", "charles.j@example.com", "555-0108", "USA", "Administration", "Coordinator", "62000", "USD", "Annual"],
        # EMP014: Age violation (under 18 or too old - let's do under 18: born 2015, hired 2020)
        ["EMP014", "Joseph", "White", "M", "2015-05-05", "2020-05-05", "joseph.w@example.com", "555-0109", "USA", "Pediatrics", "Intern", "25000", "USD", "Annual"],
        # EMP015: Duplicate Employee ID (duplicate of EMP001)
        ["EMP001", "Duplicate", "John", "M", "1985-05-12", "2010-06-01", "john.dup@example.com", "555-0100", "USA", "Cardiology", "Physician", "180000", "USD", "Annual"],
        # EMP016: Invalid phone format
        ["EMP016", "Thomas", "Harris", "M", "1990-09-09", "2020-10-10", "thomas.h@example.com", "invalid-phone", "USA", "IT", "Network Analyst", "82000", "USD", "Annual"],
        # EMP017: Salary out of range (extremely low or negative)
        ["EMP017", "Patricia", "Martin", "F", "1986-11-15", "2015-02-01", "patricia.m@example.com", "555-0111", "USA", "Cardiology", "Medical Assistant", "-500", "USD", "Annual"],
        # EMP018: Invalid Country (not mapped in lookup)
        ["EMP018", "Christopher", "Thompson", "M", "1989-12-12", "2017-06-30", "chris.t@example.com", "555-0112", "Brazil", "Administration", "Office Mgr", "65000", "USD", "Annual"],
        # EMP019: Missing Hire Date
        ["EMP019", "Barbara", "Garcia", "F", "1981-01-25", "", "barbara.g@example.com", "555-0113", "USA", "Pediatrics", "Nurse Practitioner", "98000", "USD", "Annual"],
        # EMP020: Valid record but with non-standard value representations (country "DEU", gender "O", pay_frequency "M")
        ["EMP020", "Alex", "Martinez", "O", "1993-02-28", "2022-01-15", "alex.m@example.com", "+49 172 999999", "DEU", "IT", "Developer", "72000", "EUR", "M"]
    ]
    
    with open(output_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"Generated raw legacy CSV data at: {output_path}")

def generate_eib_template(output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    wb = Workbook()
    
    # 1. Instructions Sheet
    ws1 = wb.active
    ws1.title = "Instructions"
    ws1.views.sheetView[0].showGridLines = True
    
    # Title Block
    ws1.merge_cells("A1:D2")
    title_cell = ws1["A1"]
    title_cell.value = "Workday HCM EIB Load Template (Worker Data)"
    title_cell.font = Font(name="Segoe UI", size=16, bold=True, color="FFFFFF")
    title_cell.fill = PatternFill(fill_type="solid", start_color="1F497D", end_color="1F497D")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    
    ws1["A4"] = "Description:"
    ws1["B4"] = "This template is used for importing worker records into Workday. It maps legacy data fields into Workday HCM Web Services payloads."
    ws1["A4"].font = Font(bold=True)
    
    ws1["A5"] = "Version:"
    ws1["B5"] = "WD-2026.1"
    ws1["A5"].font = Font(bold=True)
    
    ws1["A7"] = "Column Header Color Coding:"
    ws1["A7"].font = Font(bold=True, size=12)
    
    # Legend
    legend_labels = ["Required Fields", "Optional Fields", "System Keys (Reconciliation)"]
    legend_colors = ["C5D9F1", "F2F2F2", "E2EFDA"] # Blue, Gray, Green
    
    for i, (label, color) in enumerate(zip(legend_labels, legend_colors)):
        row = 8 + i
        ws1.cell(row=row, column=1).fill = PatternFill(fill_type="solid", start_color=color, end_color=color)
        ws1.cell(row=row, column=1).border = Border(left=Side(style="thin"), right=Side(style="thin"), top=Side(style="thin"), bottom=Side(style="thin"))
        ws1.cell(row=row, column=2, value=label).font = Font(name="Segoe UI", size=10)
    
    # 2. Worker Data Sheet
    ws2 = wb.create_sheet(title="Worker Data")
    ws2.views.sheetView[0].showGridLines = True
    
    headers = [
        "Employee_ID", "First_Name", "Last_Name", "Gender", "Birth_Date", 
        "Hire_Date", "Email_Address", "Phone_Number", "Country_Code", 
        "Organization_ID", "Job_Profile", "Base_Salary", "Currency", "Frequency"
    ]
    
    # Define color scheme for headers:
    # Required: ID, First_Name, Last_Name, Birth_Date, Hire_Date, Email_Address, Country_Code
    # System Key: Employee_ID (Green fill E2EFDA)
    # Required: C5D9F1 (Blue)
    # Optional: F2F2F2 (Gray)
    required_cols = {"First_Name", "Last_Name", "Birth_Date", "Hire_Date", "Email_Address", "Country_Code"}
    system_cols = {"Employee_ID"}
    
    thin_border = Border(
        left=Side(style='thin', color='BFBFBF'),
        right=Side(style='thin', color='BFBFBF'),
        top=Side(style='thin', color='BFBFBF'),
        bottom=Side(style='thin', color='BFBFBF')
    )
    
    for col_idx, header in enumerate(headers, 1):
        cell = ws2.cell(row=1, column=col_idx, value=header)
        cell.font = Font(name="Segoe UI", size=11, bold=True, color="000000")
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
        
        # Color headers
        if header in system_cols:
            cell.fill = PatternFill(fill_type="solid", start_color="E2EFDA", end_color="E2EFDA") # Pale Green
        elif header in required_cols:
            cell.fill = PatternFill(fill_type="solid", start_color="C5D9F1", end_color="C5D9F1") # Pale Blue
        else:
            cell.fill = PatternFill(fill_type="solid", start_color="F2F2F2", end_color="F2F2F2") # Pale Gray
            
        # Set column widths
        ws2.column_dimensions[ws2.cell(row=1, column=col_idx).column_letter].width = max(len(header) + 4, 15)
        
    ws2.row_dimensions[1].height = 28
    
    wb.save(output_path)
    print(f"Generated EIB template spreadsheet at: {output_path}")

if __name__ == "__main__":
    generate_csv_data("data/legacy_employees.csv")
    generate_eib_template("data/workday_eib_template.xlsx")
