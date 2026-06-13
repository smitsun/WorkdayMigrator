import re
import json
import pandas as pd
from datetime import datetime

class DataValidator:
    """
    Validates extracted legacy data against schema definitions and business rules.
    Identifies issues, flags them, and splits records into valid and quarantined datasets.
    """
    
    def __init__(self, rules_config):
        self.rules = rules_config.get("validation_rules", {})
        self.field_mappings = rules_config.get("field_mappings", {})
        self.value_mappings = rules_config.get("value_mappings", {})
        
    def validate_email(self, email):
        pattern = self.rules.get("regex_patterns", {}).get("Email_Address", "")
        if not pattern:
            return True
        return bool(re.match(pattern, str(email)))

    def validate_phone(self, phone):
        # Optional field, if blank it's fine.
        if not phone:
            return True
        pattern = self.rules.get("regex_patterns", {}).get("Phone_Number", "")
        if not pattern:
            return True
        return bool(re.match(pattern, str(phone)))

    def validate_date(self, date_str):
        if not date_str:
            return False
        # Accept YYYY-MM-DD or attempt standard conversions.
        for fmt in ('%Y-%m-%d', '%m/%d/%Y', '%d-%m-%Y', '%Y/%m/%d'):
            try:
                datetime.strptime(date_str, fmt)
                return True
            except ValueError:
                pass
        return False

    def get_parsed_date(self, date_str):
        for fmt in ('%Y-%m-%d', '%m/%d/%Y', '%d-%m-%Y', '%Y/%m/%d'):
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                pass
        return None

    def validate_record(self, raw_row) -> list:
        """
        Validates a single raw row (represented as a dictionary of legacy field name -> value).
        Returns a list of error messages. If empty, the record is valid.
        """
        errors = []
        
        # 1. Required Fields Check
        # First, let's map the raw row keys to the target field names to apply rules
        mapped_row = {}
        for legacy_col, target_col in self.field_mappings.items():
            mapped_row[target_col] = raw_row.get(legacy_col, "")
            
        required_fields = self.rules.get("required_fields", [])
        for field in required_fields:
            if not mapped_row.get(field) or mapped_row[field].strip() == "":
                # Find the legacy column name for the error message
                legacy_name = [k for k, v in self.field_mappings.items() if v == field][0]
                errors.append(f"Missing required field: '{legacy_name}' (Target: {field})")
                
        # 2. Email Format Check
        email_val = mapped_row.get("Email_Address", "")
        if email_val and not self.validate_email(email_val):
            errors.append(f"Invalid email format: '{email_val}'")
            
        # 3. Phone Format Check
        phone_val = mapped_row.get("Phone_Number", "")
        if phone_val and not self.validate_phone(phone_val):
            errors.append(f"Invalid phone format: '{phone_val}'")
            
        # 4. Date Format Checks (DOB & Hire Date)
        dob_val = mapped_row.get("Birth_Date", "")
        dob_valid = False
        if dob_val:
            if not self.validate_date(dob_val):
                errors.append(f"Invalid birth date format: '{dob_val}' (Expected YYYY-MM-DD)")
            else:
                dob_valid = True
                
        hire_val = mapped_row.get("Hire_Date", "")
        hire_valid = False
        if hire_val:
            if not self.validate_date(hire_val):
                errors.append(f"Invalid hire date format: '{hire_val}' (Expected YYYY-MM-DD)")
            else:
                hire_valid = True

        # 5. Business Age Verification (Age must be >= 18 at hire date)
        if dob_valid and hire_valid:
            dob_dt = self.get_parsed_date(dob_val)
            hire_dt = self.get_parsed_date(hire_val)
            if dob_dt and hire_dt:
                age_at_hire = (hire_dt - dob_dt).days / 365.25
                if age_at_hire < 18:
                    errors.append(f"Age at hire is {age_at_hire:.1f} years, which is under 18")
                elif age_at_hire > 100:
                    errors.append(f"Age at hire is {age_at_hire:.1f} years, which is implausible (>100)")
                    
        # 6. Salary Range Checks
        sal_val = mapped_row.get("Base_Salary", "")
        if sal_val:
            try:
                salary_float = float(sal_val)
                sal_range = self.rules.get("value_ranges", {}).get("Base_Salary", {})
                if "min" in sal_range and salary_float < sal_range["min"]:
                    errors.append(f"Salary {salary_float} is below minimum allowed range ({sal_range['min']})")
                if "max" in sal_range and salary_float > sal_range["max"]:
                    errors.append(f"Salary {salary_float} is above maximum allowed range ({sal_range['max']})")
            except ValueError:
                errors.append(f"Invalid numeric value for Salary: '{sal_val}'")
                
        # 7. Country Mapping validation (Country must be standard name/abbreviation)
        legacy_country = raw_row.get("country", "")
        country_lookups = self.value_mappings.get("country", {})
        if legacy_country and legacy_country not in country_lookups:
            errors.append(f"Unsupported Country: '{legacy_country}' (Not found in mapping rules)")
            
        return errors

    def validate_dataframe(self, df: pd.DataFrame):
        """
        Validates the entire DataFrame.
        Splits data into a valid records DataFrame and a quarantined records DataFrame.
        Adds error logging to quarantined data.
        """
        records = df.to_dict(orient="records")
        valid_records = []
        quarantine_records = []
        
        # Keep track of seen IDs to detect duplicates
        seen_ids = set()
        
        for record in records:
            errors = self.validate_record(record)
            emp_id = record.get("emp_id", "").strip()
            
            # Duplicate Employee ID check
            if emp_id:
                if emp_id in seen_ids:
                    errors.append(f"Duplicate Employee ID: '{emp_id}'")
                else:
                    seen_ids.add(emp_id)
            else:
                errors.append("Employee ID is missing or blank")
                
            if not errors:
                valid_records.append(record)
            else:
                # Add errors column to quarantine record
                q_record = record.copy()
                q_record["validation_errors"] = "; ".join(errors)
                quarantine_records.append(q_record)
                
        valid_df = pd.DataFrame(valid_records) if valid_records else pd.DataFrame(columns=df.columns)
        quarantine_df = pd.DataFrame(quarantine_records) if quarantine_records else pd.DataFrame(columns=list(df.columns) + ["validation_errors"])
        
        return valid_df, quarantine_df
