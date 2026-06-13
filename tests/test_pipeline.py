import unittest
import os
import sys
import pandas as pd
import json

# Add project root to sys.path to allow importing src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.extractor import DataExtractor
from src.core.validator import DataValidator
from src.core.transformer import DataTransformer
from src.core.loader import EIBLoader
from src.core.reconciliation import ReconciliationEngine
from src.core.generate_mock_data import generate_csv_data, generate_eib_template

class TestWorkdayMigrationPipeline(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # Setup paths and configuration
        cls.test_dir = os.path.dirname(__file__)
        cls.project_root = os.path.abspath(os.path.join(cls.test_dir, '..'))
        
        cls.mappings_file = os.path.join(cls.project_root, 'src', 'config', 'mappings.json')
        cls.mock_csv = os.path.join(cls.project_root, 'data', 'legacy_employees.csv')
        cls.template_xlsx = os.path.join(cls.project_root, 'data', 'workday_eib_template.xlsx')
        cls.output_xlsx = os.path.join(cls.project_root, 'data', 'outputs', 'test_eib_output.xlsx')
        
        # Ensure mappings.json and mock data exist
        with open(cls.mappings_file, 'r', encoding='utf-8') as f:
            cls.config = json.load(f)
            
        generate_csv_data(cls.mock_csv)
        generate_eib_template(cls.template_xlsx)

    def test_01_extractor(self):
        extractor = DataExtractor(self.mock_csv)
        df = extractor.extract()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertFalse(df.empty)
        # Check standardizations (lower case headers)
        self.assertIn("emp_id", df.columns)
        self.assertIn("first_name", df.columns)
        
    def test_02_validator(self):
        extractor = DataExtractor(self.mock_csv)
        raw_df = extractor.extract()
        
        validator = DataValidator(self.config)
        valid_df, quarantine_df = validator.validate_dataframe(raw_df)
        
        # Verify invalid records are filtered out
        self.assertFalse(valid_df.empty)
        self.assertFalse(quarantine_df.empty)
        
        # Total generated records is 20: 11 valid, 9 invalid
        # Note: EMP001 (valid) + EMP015 (duplicate EMP001, so invalid) -> 11 valid, 9 invalid
        self.assertEqual(len(valid_df), 11)
        self.assertEqual(len(quarantine_df), 9)
        
        # EMP010 (missing first_name) must be in quarantine
        emp10_row = quarantine_df[quarantine_df['emp_id'] == 'EMP010']
        self.assertFalse(emp10_row.empty)
        self.assertIn("Missing required field: 'first_name'", emp10_row.iloc[0]['validation_errors'])
        
        # EMP012 (invalid email format) must be in quarantine
        emp12_row = quarantine_df[quarantine_df['emp_id'] == 'EMP012']
        self.assertFalse(emp12_row.empty)
        self.assertIn("Invalid email format", emp12_row.iloc[0]['validation_errors'])
        
        # EMP014 (Age under 18) must be in quarantine
        emp14_row = quarantine_df[quarantine_df['emp_id'] == 'EMP014']
        self.assertFalse(emp14_row.empty)
        self.assertIn("under 18", emp14_row.iloc[0]['validation_errors'])

    def test_03_transformer(self):
        extractor = DataExtractor(self.mock_csv)
        raw_df = extractor.extract()
        
        validator = DataValidator(self.config)
        valid_df, _ = validator.validate_dataframe(raw_df)
        
        transformer = DataTransformer(self.config)
        transformed_df = transformer.transform_dataframe(valid_df)
        
        # Check that headers are transformed to Workday equivalents
        self.assertIn("Employee_ID", transformed_df.columns)
        self.assertIn("First_Name", transformed_df.columns)
        self.assertIn("Country_Code", transformed_df.columns)
        self.assertNotIn("emp_id", transformed_df.columns)
        
        # Check value mapping: EMP002 originally "United States" -> transformed to "USA"
        emp2_row = transformed_df[transformed_df['Employee_ID'] == 'EMP002']
        self.assertEqual(emp2_row.iloc[0]['Country_Code'], 'USA')
        
        # Check value mapping: EMP006 originally "DE" -> transformed to "DEU"
        emp6_row = transformed_df[transformed_df['Employee_ID'] == 'EMP006']
        self.assertEqual(emp6_row.iloc[0]['Country_Code'], 'DEU')
        
        # Check gender mapping: EMP005 originally "M" -> transformed to "Male"
        emp5_row = transformed_df[transformed_df['Employee_ID'] == 'EMP005']
        self.assertEqual(emp5_row.iloc[0]['Gender'], 'Male')
        
        # Check date standardization format
        # EMP020 date of birth format standardisation check
        emp20_row = transformed_df[transformed_df['Employee_ID'] == 'EMP020']
        self.assertEqual(emp20_row.iloc[0]['Birth_Date'], '1993-02-28')
        
        # EMP013 date of birth format standardisation check (originally 12/25/1984 -> 1984-12-25)
        emp13_row = transformed_df[transformed_df['Employee_ID'] == 'EMP013']
        self.assertEqual(emp13_row.iloc[0]['Birth_Date'], '1984-12-25')

    def test_04_loader_and_reconciliation(self):
        extractor = DataExtractor(self.mock_csv)
        raw_df = extractor.extract()
        
        validator = DataValidator(self.config)
        valid_df, quarantine_df = validator.validate_dataframe(raw_df)
        
        transformer = DataTransformer(self.config)
        transformed_df = transformer.transform_dataframe(valid_df)
        logs = transformer.get_logs()
        
        # Run loader
        loader = EIBLoader(self.template_xlsx)
        loader.load_data(transformed_df, self.output_xlsx)
        self.assertTrue(os.path.exists(self.output_xlsx))
        
        # Run reconciler
        reconciler = ReconciliationEngine(raw_df, valid_df, quarantine_df, logs)
        report = reconciler.generate_report()
        
        self.assertEqual(report["reconciliation_counts"]["source_record_count"], 20)
        self.assertEqual(report["reconciliation_counts"]["target_record_count"], 11)
        self.assertEqual(report["reconciliation_counts"]["quarantine_record_count"], 9)
        self.assertEqual(report["reconciliation_counts"]["success_rate_percentage"], 55.0)

if __name__ == '__main__':
    unittest.main()
