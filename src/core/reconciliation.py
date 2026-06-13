import pandas as pd
import json
import os
from datetime import datetime

class ReconciliationEngine:
    """
    Computes count reconciliations, data quality scores, and aggregates error categories.
    Generates Audit Evidence and logs, replicating QA exit report procedures.
    """
    
    def __init__(self, raw_df, valid_df, quarantine_df, transformation_logs):
        self.raw_df = raw_df
        self.valid_df = valid_df
        self.quarantine_df = quarantine_df
        self.transformation_logs = transformation_logs
        self.run_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def generate_report(self) -> dict:
        total_raw = len(self.raw_df)
        total_valid = len(self.valid_df)
        total_quarantine = len(self.quarantine_df)
        
        success_rate = (total_valid / total_raw * 100) if total_raw > 0 else 0.0
        
        # Analyze quarantine error categories
        error_distribution = {}
        error_records = []
        
        if not self.quarantine_df.empty:
            for _, row in self.quarantine_df.iterrows():
                errors_str = row.get("validation_errors", "")
                individual_errors = [e.strip() for e in errors_str.split(";") if e.strip()]
                
                emp_id = row.get("emp_id", "UNKNOWN")
                name = f"{row.get('first_name', '')} {row.get('last_name', '')}".strip()
                
                error_records.append({
                    "emp_id": emp_id,
                    "name": name if name else "N/A",
                    "errors": individual_errors,
                    "raw_data": row.drop("validation_errors").to_dict()
                })
                
                for error in individual_errors:
                    # Categorize error based on key phrases
                    category = "Other Validation"
                    if "Missing required field" in error:
                        category = "Missing Required Field"
                    elif "email format" in error:
                        category = "Invalid Email Format"
                    elif "phone format" in error:
                        category = "Invalid Phone Format"
                    elif "date format" in error:
                        category = "Invalid Date Format"
                    elif "Age at hire" in error or "under 18" in error:
                        category = "Age Restriction Violation"
                    elif "Duplicate Employee ID" in error:
                        category = "Duplicate Employee ID"
                    elif "Salary" in error:
                        category = "Salary Limit Violation"
                    elif "Unsupported Country" in error:
                        category = "Country Mapping Error"
                        
                    error_distribution[category] = error_distribution.get(category, 0) + 1
                    
        # Structure the reconciliation summary
        summary = {
            "execution_metadata": {
                "timestamp": self.run_time,
                "status": "COMPLETED_WITH_WARNINGS" if total_quarantine > 0 else "COMPLETED_SUCCESSFULLY",
            },
            "reconciliation_counts": {
                "source_record_count": total_raw,
                "target_record_count": total_valid,
                "quarantine_record_count": total_quarantine,
                "success_rate_percentage": round(success_rate, 2)
            },
            "data_quality_metrics": {
                "overall_data_health_score": round(success_rate, 2),
                "error_categories_distribution": error_distribution
            },
            "quarantine_audit_trail": error_records,
            "transformation_audit_trail": self.transformation_logs
        }
        
        return summary

    def save_report_json(self, output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        report = self.generate_report()
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
        print(f"Reconciliation JSON report saved to: {output_path}")
        return report

    def generate_html_report(self, summary_report: dict, output_path: str):
        """
        Creates a beautifully styled static HTML report to present as audit evidence.
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        counts = summary_report["reconciliation_counts"]
        meta = summary_report["execution_metadata"]
        dq = summary_report["data_quality_metrics"]
        
        # Build HTML table for quarantined records
        q_rows = ""
        for record in summary_report["quarantine_audit_trail"]:
            errors_html = "".join([f"<span class='error-tag'>{err}</span>" for err in record["errors"]])
            q_rows += f"""
            <tr>
                <td style="font-weight:bold;">{record['emp_id']}</td>
                <td>{record['name']}</td>
                <td>{errors_html}</td>
                <td><pre>{json.dumps(record['raw_data'], indent=1)}</pre></td>
            </tr>
            """
            
        # Build HTML table for transformations
        t_rows = ""
        for log in summary_report["transformation_audit_trail"]:
            t_rows += f"""
            <tr>
                <td>{log['emp_id']}</td>
                <td><span class="field-name">{log['field']}</span></td>
                <td class="old-val">{log['original_value']}</td>
                <td class="new-val">→ {log['transformed_value']}</td>
                <td style="color: #64748b; font-size: 0.9em;">{log['reason']}</td>
            </tr>
            """
            
        # Build error chart/legend
        err_distribution_html = ""
        for cat, cnt in dq["error_categories_distribution"].items():
            err_distribution_html += f"""
            <div class="distribution-item">
                <span class="category-name">{cat}</span>
                <div class="progress-bar-container">
                    <div class="progress-bar" style="width: {min(100, cnt * 20)}%;"></div>
                </div>
                <span class="category-count">{cnt}</span>
            </div>
            """
            
        if not err_distribution_html:
            err_distribution_html = "<p style='color: #22c55e;'>No errors detected during validation.</p>"

        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <title>Workday Migration Reconciliation & Audit Report</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background-color: #0f172a;
                    color: #e2e8f0;
                    margin: 0;
                    padding: 20px;
                }}
                .report-container {{
                    max-width: 1200px;
                    margin: 0 auto;
                    background-color: #1e293b;
                    border-radius: 12px;
                    padding: 30px;
                    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
                    border: 1px solid #334155;
                }}
                h1, h2, h3 {{
                    color: #38bdf8;
                }}
                .header-flex {{
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    border-bottom: 2px solid #334155;
                    padding-bottom: 20px;
                    margin-bottom: 25px;
                }}
                .meta-badge {{
                    background-color: #334155;
                    padding: 8px 16px;
                    border-radius: 6px;
                    font-size: 0.9em;
                }}
                .stats-grid {{
                    display: grid;
                    grid-template-columns: repeat(4, 1fr);
                    gap: 20px;
                    margin-bottom: 30px;
                }}
                .stat-card {{
                    background-color: #0f172a;
                    border: 1px solid #334155;
                    border-radius: 8px;
                    padding: 20px;
                    text-align: center;
                }}
                .stat-val {{
                    font-size: 2em;
                    font-weight: bold;
                    margin-top: 10px;
                    color: #f8fafc;
                }}
                .success {{ color: #22c55e; }}
                .quarantine {{ color: #ef4444; }}
                .source {{ color: #3b82f6; }}
                .target {{ color: #a855f7; }}
                
                .grid-2 {{
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 30px;
                    margin-bottom: 30px;
                }}
                .panel {{
                    background-color: #0f172a;
                    border: 1px solid #334155;
                    border-radius: 8px;
                    padding: 20px;
                }}
                
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 15px;
                    font-size: 0.9em;
                }}
                th, td {{
                    padding: 12px;
                    text-align: left;
                    border-bottom: 1px solid #334155;
                }}
                th {{
                    background-color: #1e293b;
                    color: #38bdf8;
                }}
                tr:hover {{
                    background-color: #1e293b;
                }}
                .error-tag {{
                    display: inline-block;
                    background-color: #7f1d1d;
                    color: #fca5a5;
                    padding: 3px 8px;
                    border-radius: 4px;
                    margin: 2px;
                    font-size: 0.8em;
                    border: 1px solid #b91c1c;
                }}
                pre {{
                    margin: 0;
                    font-family: monospace;
                    font-size: 0.85em;
                    color: #94a3b8;
                    max-height: 100px;
                    overflow-y: auto;
                }}
                .field-name {{
                    font-family: monospace;
                    color: #fb7185;
                }}
                .old-val {{ color: #f43f5e; text-decoration: line-through; }}
                .new-val {{ color: #10b981; font-weight: bold; }}
                
                /* Distribution list */
                .distribution-item {{
                    display: flex;
                    align-items: center;
                    margin-bottom: 12px;
                }}
                .category-name {{
                    width: 180px;
                    font-size: 0.9em;
                }}
                .progress-bar-container {{
                    flex-grow: 1;
                    background-color: #334155;
                    height: 10px;
                    border-radius: 5px;
                    margin: 0 15px;
                    overflow: hidden;
                }}
                .progress-bar {{
                    background-color: #ef4444;
                    height: 100%;
                    border-radius: 5px;
                }}
                .category-count {{
                    font-weight: bold;
                    width: 30px;
                    text-align: right;
                }}
            </style>
        </head>
        <body>
            <div class="report-container">
                <div class="header-flex">
                    <div>
                        <h1 style="margin:0;">Workday Migration Reconciliation & Audit Report</h1>
                        <p style="margin:5px 0 0 0; color:#94a3b8;">Pre-load QA validation & conversion reconciliation trail</p>
                    </div>
                    <div class="meta-badge">
                        Executed At: <strong>{meta['timestamp']}</strong><br/>
                        Status: <strong class="{ 'success' if meta['status'] == 'COMPLETED_SUCCESSFULLY' else 'quarantine' }">{meta['status']}</strong>
                    </div>
                </div>
                
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="source">Total Source Records</div>
                        <div class="stat-val">{counts['source_record_count']}</div>
                    </div>
                    <div class="stat-card">
                        <div class="target">Total Valid Records</div>
                        <div class="stat-val">{counts['target_record_count']}</div>
                    </div>
                    <div class="stat-card">
                        <div class="quarantine">Total Quarantined Records</div>
                        <div class="stat-val">{counts['quarantine_record_count']}</div>
                    </div>
                    <div class="stat-card">
                        <div class="success">Migration Success Rate</div>
                        <div class="stat-val">{counts['success_rate_percentage']}%</div>
                    </div>
                </div>
                
                <div class="grid-2">
                    <div class="panel">
                        <h2>Data Quality Health Analysis</h2>
                        <p style="color:#94a3b8; font-size: 0.9em;">Frequency of validation rule failures across legacy dataset.</p>
                        <div style="margin-top: 25px;">
                            {err_distribution_html}
                        </div>
                    </div>
                    
                    <div class="panel">
                        <h2>Data Quality Audit Metrics</h2>
                        <table style="margin-top: 20px;">
                            <tr>
                                <td>Data Completeness Score</td>
                                <td style="text-align:right; font-weight:bold;" class="success">
                                    {round(100 - (len(self.quarantine_df[self.quarantine_df['validation_errors'].str.contains('Missing')]) / counts['source_record_count'] * 100), 1) if counts['source_record_count'] > 0 and not self.quarantine_df.empty else 100}%
                                </td>
                            </tr>
                            <tr>
                                <td>Format Validity Score</td>
                                <td style="text-align:right; font-weight:bold;" class="success">
                                    {round(100 - (len(self.quarantine_df[self.quarantine_df['validation_errors'].str.contains('Format|Invalid')]) / counts['source_record_count'] * 100), 1) if counts['source_record_count'] > 0 and not self.quarantine_df.empty else 100}%
                                </td>
                            </tr>
                            <tr>
                                <td>Business Rules Validity Score</td>
                                <td style="text-align:right; font-weight:bold;" class="success">
                                    {round(100 - (len(self.quarantine_df[self.quarantine_df['validation_errors'].str.contains('Age|Salary|Country')]) / counts['source_record_count'] * 100), 1) if counts['source_record_count'] > 0 and not self.quarantine_df.empty else 100}%
                                </td>
                            </tr>
                            <tr>
                                <td>Integrity Score (Duplicates)</td>
                                <td style="text-align:right; font-weight:bold;" class="success">
                                    {round(100 - (len(self.quarantine_df[self.quarantine_df['validation_errors'].str.contains('Duplicate')]) / counts['source_record_count'] * 100), 1) if counts['source_record_count'] > 0 and not self.quarantine_df.empty else 100}%
                                </td>
                            </tr>
                        </table>
                    </div>
                </div>
                
                <div class="panel" style="margin-bottom: 30px;">
                    <h2>Transformation Change Log (Audit Trail)</h2>
                    <p style="color:#94a3b8; font-size: 0.9em;">List of specific automatic conversion rules applied to source columns to conform to the Workday HCM People Data Model.</p>
                    { f"<p style='color:#22c55e;'>No records required formatting adjustments.</p>" if not summary_report["transformation_audit_trail"] else f"""
                    <div style="max-height: 300px; overflow-y: auto;">
                        <table>
                            <thead>
                                <tr>
                                    <th>Employee ID</th>
                                    <th>Field Mapped</th>
                                    <th>Source Value</th>
                                    <th>Transformed Value</th>
                                    <th>Transformation Description</th>
                                </tr>
                            </thead>
                            <tbody>
                                {t_rows}
                            </tbody>
                        </table>
                    </div>
                    """}
                </div>
                
                <div class="panel">
                    <h2>Quarantined Records & Discrepancies</h2>
                    <p style="color:#94a3b8; font-size: 0.9em;">Records that failed validation and were excluded from the EIB loader payload. These require remediation by the data governance team.</p>
                    { f"<p style='color:#22c55e;'>Zero records quarantined. All inputs successfully converted.</p>" if not summary_report["quarantine_audit_trail"] else f"""
                    <div style="max-height: 400px; overflow-y: auto;">
                        <table>
                            <thead>
                                <tr>
                                    <th>Employee ID</th>
                                    <th>Name</th>
                                    <th>Failed Validation Rules</th>
                                    <th>Raw Input Values</th>
                                </tr>
                            </thead>
                            <tbody>
                                {q_rows}
                            </tbody>
                        </table>
                    </div>
                    """}
                </div>
            </div>
        </body>
        </html>
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"HTML Reconciliation audit report generated at: {output_path}")
