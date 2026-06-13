import os
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
import pandas as pd
import json

class EIBLoader:
    """
    Loads transformed worker data into a Workday-compatible Excel EIB Template.
    Ensures correct headers, formats, and styles match the Workday requirements.
    """
    
    def __init__(self, template_path):
        self.template_path = template_path
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"EIB template file not found at: {template_path}")
            
    def load_data(self, transformed_df: pd.DataFrame, output_path: str):
        """
        Appends the transformed DataFrame rows into the 'Worker Data' sheet of the Excel EIB template.
        Applies cell formatting and saves the output.
        """
        # Load workbook
        wb = openpyxl.load_workbook(self.template_path)
        
        if "Worker Data" not in wb.sheetnames:
            raise ValueError("Template workbook does not contain a 'Worker Data' sheet.")
            
        ws = wb["Worker Data"]
        
        # Read the headers from row 1
        headers = [ws.cell(row=1, column=col).value for col in range(1, ws.max_column + 1)]
        
        # Define styling
        thin_border = Border(
            left=Side(style='thin', color='D9D9D9'),
            right=Side(style='thin', color='D9D9D9'),
            top=Side(style='thin', color='D9D9D9'),
            bottom=Side(style='thin', color='D9D9D9')
        )
        regular_font = Font(name="Segoe UI", size=10)
        
        # Clear existing data rows (if any, below header row 1)
        if ws.max_row > 1:
            ws.delete_rows(2, ws.max_row - 1)
            
        # Write transformed data
        for row_idx, record in enumerate(transformed_df.to_dict(orient="records"), start=2):
            for col_idx, col_name in enumerate(headers, start=1):
                val = record.get(col_name, "")
                
                # Write to cell
                cell = ws.cell(row=row_idx, column=col_idx, value=val)
                cell.font = regular_font
                cell.border = thin_border
                
                # Format cell based on data types
                if col_name == "Base_Salary" and val != "":
                    try:
                        cell.value = float(val)
                        cell.number_format = "$#,##0.00"
                        cell.alignment = Alignment(horizontal="right")
                    except ValueError:
                        cell.alignment = Alignment(horizontal="left")
                elif col_name in ["Birth_Date", "Hire_Date"]:
                    cell.alignment = Alignment(horizontal="center")
                    # Force text format for date to prevent Excel from changing formatting
                    cell.number_format = "@"
                elif col_name in ["Employee_ID", "Country_Code", "Gender", "Currency", "Frequency"]:
                    cell.alignment = Alignment(horizontal="center")
                else:
                    cell.alignment = Alignment(horizontal="left")
                    
            # Set row height
            ws.row_dimensions[row_idx].height = 20
            
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        wb.save(output_path)
        print(f"Successfully loaded {len(transformed_df)} records into Workday EIB sheet: {output_path}")

    def export_json_payloads(self, transformed_df: pd.DataFrame, output_json_path: str):
        """
        Exports the data as a list of JSON payloads matching Workday Worker Web Services schema layout.
        This represents API integration payload readiness.
        """
        payloads = []
        for record in transformed_df.to_dict(orient="records"):
            # Structure into a Workday Worker Web Service Mock JSON format
            wd_payload = {
                "Worker_Synchronize": {
                    "Worker_Data": {
                        "Worker_ID": record.get("Employee_ID"),
                        "Personal_Information": {
                            "Name_Data": {
                                "First_Name": record.get("First_Name"),
                                "Last_Name": record.get("Last_Name")
                            },
                            "Gender_Reference": {
                                "Gender_ID": record.get("Gender")
                            },
                            "Birth_Date": record.get("Birth_Date")
                        },
                        "Employment_Information": {
                            "Hire_Date": record.get("Hire_Date"),
                            "Job_Details": {
                                "Job_Profile_Reference": {
                                    "Job_Profile_ID": record.get("Job_Profile")
                                },
                                "Organization_Reference": {
                                    "Organization_ID": record.get("Organization_ID")
                                }
                            }
                        },
                        "Compensation_Information": {
                            "Salary_Data": {
                                "Amount": record.get("Base_Salary"),
                                "Currency_Reference": {
                                    "Currency_Code": record.get("Currency")
                                },
                                "Frequency_Reference": {
                                    "Frequency_Code": record.get("Frequency")
                                }
                            }
                        },
                        "Contact_Information": {
                            "Email_Address": record.get("Email_Address"),
                            "Phone_Number": record.get("Phone_Number")
                        }
                    }
                }
            }
            payloads.append(wd_payload)
            
        os.makedirs(os.path.dirname(output_json_path), exist_ok=True)
        with open(output_json_path, 'w', encoding='utf-8') as f:
            json.dump(payloads, f, indent=2)
        print(f"Exported Workday Mock API payloads to: {output_json_path}")
