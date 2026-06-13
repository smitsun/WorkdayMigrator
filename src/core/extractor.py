import pandas as pd
import os

class DataExtractor:
    """
    Handles reading raw files (CSV or Excel) and loading them into a unified Pandas DataFrame.
    Performs initial file checks and basic cleanups like stripping spaces and handling NaNs.
    """
    
    def __init__(self, file_path):
        self.file_path = file_path
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Source file not found at: {file_path}")
            
    def extract(self) -> pd.DataFrame:
        ext = os.path.splitext(self.file_path)[1].lower()
        
        try:
            if ext == '.csv':
                df = pd.read_csv(self.file_path, dtype=str)
            elif ext in ['.xls', '.xlsx']:
                df = pd.read_excel(self.file_path, dtype=str)
            else:
                raise ValueError(f"Unsupported file extension: {ext}. Only CSV and Excel files are supported.")
        except Exception as e:
            raise IOError(f"Failed to read file {self.file_path}. Error: {str(e)}")
            
        # Basic formatting and cleanup.
        # Trim whitespace from all column headers.
        df.columns = [c.strip().lower() for c in df.columns]
        
        # Replace all NaN values with empty string and strip string values
        df = df.fillna("")
        for col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            
        return df

if __name__ == "__main__":
    # Test extractor
    import sys
    print("Testing Extractor...")
    test_path = "data/legacy_employees.csv"
    if os.path.exists(test_path):
        extractor = DataExtractor(test_path)
        data = extractor.extract()
        print(f"Successfully extracted {len(data)} rows.")
        print("Columns found:", list(data.columns))
    else:
        print(f"Test file not found at {test_path}. Run generate_mock_data.py first.")
