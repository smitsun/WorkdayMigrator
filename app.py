import os
import json
import pandas as pd
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename

# Import our migration core engine
from src.core.extractor import DataExtractor
from src.core.validator import DataValidator
from src.core.transformer import DataTransformer
from src.core.loader import EIBLoader
from src.core.reconciliation import ReconciliationEngine

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'data', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # 16MB limit

# Ensure necessary directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(os.path.join(os.getcwd(), 'data', 'outputs'), exist_ok=True)

MAPPINGS_FILE = os.path.join(os.getcwd(), 'src', 'config', 'mappings.json')
TEMPLATE_FILE = os.path.join(os.getcwd(), 'data', 'workday_eib_template.xlsx')
OUTPUT_EIB_FILE = os.path.join(os.getcwd(), 'data', 'outputs', 'workday_eib_output.xlsx')
OUTPUT_PAYLOADS_FILE = os.path.join(os.getcwd(), 'data', 'outputs', 'workday_worker_payloads.json')
RECON_JSON_FILE = os.path.join(os.getcwd(), 'data', 'outputs', 'reconciliation_report.json')
RECON_HTML_FILE = os.path.join(os.getcwd(), 'data', 'outputs', 'reconciliation_report.html')

def get_mappings():
    if os.path.exists(MAPPINGS_FILE):
        with open(MAPPINGS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_mappings(mappings_dict):
    with open(MAPPINGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(mappings_dict, f, indent=2)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/config', methods=['GET', 'POST'])
def config_api():
    if request.method == 'GET':
        return jsonify(get_mappings())
    else:
        try:
            new_config = request.get_json()
            if not new_config:
                return jsonify({"error": "Invalid JSON format"}), 400
            save_mappings(new_config)
            return jsonify({"status": "success", "message": "Mappings configuration updated successfully"})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

@app.route('/api/upload', methods=['POST'])
def upload_file():
    use_default = request.form.get('use_default') == 'true'
    file_path = ""
    
    if use_default:
        file_path = os.path.join(os.getcwd(), 'data', 'legacy_employees.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Default mock file not found. Please run mock data generation."}), 404
    else:
        if 'file' not in request.files:
            return jsonify({"error": "No file part in the request"}), 400
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected for uploading"}), 400
            
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
    try:
        # Run migration pipeline
        # 1. Configuration
        mappings_cfg = get_mappings()
        
        # 2. Extract
        extractor = DataExtractor(file_path)
        raw_df = extractor.extract()
        
        # 3. Validate
        validator = DataValidator(mappings_cfg)
        valid_df, quarantine_df = validator.validate_dataframe(raw_df)
        
        # 4. Transform
        transformer = DataTransformer(mappings_cfg)
        transformed_df = transformer.transform_dataframe(valid_df)
        transform_logs = transformer.get_logs()
        
        # 5. Load
        loader = EIBLoader(TEMPLATE_FILE)
        loader.load_data(transformed_df, OUTPUT_EIB_FILE)
        loader.export_json_payloads(transformed_df, OUTPUT_PAYLOADS_FILE)
        
        # 6. Reconcile
        reconciler = ReconciliationEngine(raw_df, valid_df, quarantine_df, transform_logs)
        report_summary = reconciler.save_report_json(RECON_JSON_FILE)
        reconciler.generate_html_report(report_summary, RECON_HTML_FILE)
        
        return jsonify({
            "status": "success",
            "message": "Migration execution completed successfully",
            "summary": report_summary
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Pipeline failure: {str(e)}"}), 500

@app.route('/api/download/eib', methods=['GET'])
def download_eib():
    if os.path.exists(OUTPUT_EIB_FILE):
        return send_file(OUTPUT_EIB_FILE, as_attachment=True, download_name="Workday_Worker_EIB_Output.xlsx")
    return jsonify({"error": "EIB output file not generated yet"}), 404

@app.route('/api/download/report', methods=['GET'])
def download_report():
    if os.path.exists(RECON_HTML_FILE):
        return send_file(RECON_HTML_FILE, as_attachment=True, download_name="Migration_Reconciliation_Report.html")
    return jsonify({"error": "Reconciliation HTML report not generated yet"}), 404

if __name__ == '__main__':
    # Generate mock files initially if they don't exist
    mock_file = os.path.join(os.getcwd(), 'data', 'legacy_employees.csv')
    if not os.path.exists(mock_file) or not os.path.exists(TEMPLATE_FILE):
        print("Mock files missing. Invoking data generation script...")
        from src.core.generate_mock_data import generate_csv_data, generate_eib_template
        generate_csv_data(mock_file)
        generate_eib_template(TEMPLATE_FILE)
        
    app.run(host='127.0.0.1', port=5000, debug=True)
