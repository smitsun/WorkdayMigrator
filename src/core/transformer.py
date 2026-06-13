import pandas as pd
import json
from datetime import datetime

class DataTransformer:
    """
    Applies schema mappings and data conversions on the validated legacy dataset.
    Standardizes values such as genders, countries, date formats, and department/org codes
    based on config mappings. Track changes for reconciliation audit trail.
    """
    
    def __init__(self, mappings_config):
        self.field_mappings = mappings_config.get("field_mappings", {})
        self.value_mappings = mappings_config.get("value_mappings", {})
        self.transformation_log = [] # List to hold logs of specific changes made

    def standardize_date(self, date_str):
        if not date_str:
            return ""
        for fmt in ('%Y-%m-%d', '%m/%d/%Y', '%d-%m-%Y', '%Y/%m/%d'):
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime('%Y-%m-%d')
            except ValueError:
                pass
        return date_str

    def transform_record(self, raw_record: dict, record_index: int) -> dict:
        """
        Transforms a single raw record. Maps fields to target schema and performs value translations.
        """
        transformed = {}
        emp_id = raw_record.get("emp_id", f"INDEX_{record_index}")
        
        # 1. Schema Mapping & Value Conversions
        for legacy_col, target_col in self.field_mappings.items():
            val = raw_record.get(legacy_col, "")
            
            # Perform specific transformations based on target field
            if target_col in ["Birth_Date", "Hire_Date"] and val:
                standardized_val = self.standardize_date(val)
                if standardized_val != val:
                    self.transformation_log.append({
                        "emp_id": emp_id,
                        "field": target_col,
                        "original_value": val,
                        "transformed_value": standardized_val,
                        "reason": f"Standardized date format to YYYY-MM-DD"
                    })
                transformed[target_col] = standardized_val
                
            elif target_col == "Gender" and val:
                gender_map = self.value_mappings.get("gender", {})
                standardized_val = gender_map.get(val, val)
                if standardized_val != val:
                    self.transformation_log.append({
                        "emp_id": emp_id,
                        "field": "Gender",
                        "original_value": val,
                        "transformed_value": standardized_val,
                        "reason": "Mapped gender code to Workday gender value"
                    })
                transformed[target_col] = standardized_val
                
            elif target_col == "Country_Code" and val:
                country_map = self.value_mappings.get("country", {})
                standardized_val = country_map.get(val, val)
                if standardized_val != val:
                    self.transformation_log.append({
                        "emp_id": emp_id,
                        "field": "Country_Code",
                        "original_value": val,
                        "transformed_value": standardized_val,
                        "reason": "Mapped country name/abbr to ISO 3-letter country code"
                    })
                transformed[target_col] = standardized_val
                
            elif target_col == "Organization_ID" and val:
                dept_map = self.value_mappings.get("legacy_dept", {})
                standardized_val = dept_map.get(val, val)
                if standardized_val != val:
                    self.transformation_log.append({
                        "emp_id": emp_id,
                        "field": "Organization_ID",
                        "original_value": val,
                        "transformed_value": standardized_val,
                        "reason": "Mapped legacy department to Workday Organization ID"
                    })
                transformed[target_col] = standardized_val
                
            elif target_col == "Frequency" and val:
                freq_map = self.value_mappings.get("pay_frequency", {})
                standardized_val = freq_map.get(val, val)
                if standardized_val != val:
                    self.transformation_log.append({
                        "emp_id": emp_id,
                        "field": "Frequency",
                        "original_value": val,
                        "transformed_value": standardized_val,
                        "reason": "Mapped frequency abbreviation to Workday frequency value"
                    })
                transformed[target_col] = standardized_val
                
            elif target_col == "Base_Salary" and val:
                # Store as numeric format.
                try:
                    cleaned_val = float(val)
                    transformed[target_col] = cleaned_val
                except ValueError:
                    transformed[target_col] = val
            else:
                # Default mapping (no specific logic)
                transformed[target_col] = val
                
        return transformed

    def transform_dataframe(self, valid_df: pd.DataFrame) -> pd.DataFrame:
        """
        Transforms the entire valid DataFrame.
        """
        self.transformation_log = [] # Reset log
        if valid_df.empty:
            return pd.DataFrame(columns=list(self.field_mappings.values()))
            
        records = valid_df.to_dict(orient="records")
        transformed_records = []
        
        for idx, record in enumerate(records):
            transformed_rec = self.transform_record(record, idx)
            transformed_records.append(transformed_rec)
            
        transformed_df = pd.DataFrame(transformed_records)
        return transformed_df
        
    def get_logs(self):
        return self.transformation_log
