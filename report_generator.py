# Medical AI Data Validator - HTML Report Generator
# Everything in English as requested.

import os
import base64
from typing import Dict, Any

def generate_html_report(results: Dict[str, Any], output_report_path: str = "data_quality_report.html", plot_path: str = "data_quality_plot.png"):
    """
    Generates a premium dark-themed HTML report displaying the data validation results.
    Embeds the matplotlib diagnostic plot as an inline base64 image.
    """
    summary = results.get("summary", {})
    total = summary.get("total_files", 0)
    valid = summary.get("valid_files", 0)
    invalid = summary.get("invalid_files", 0)
    
    critical_count = summary.get("critical_count", 0)
    error_count = summary.get("error_count", 0)
    warning_count = summary.get("warning_count", 0)
    
    # Calculate health score
    health_score = (valid / total * 100) if total > 0 else 0
    if health_score >= 90:
        score_color = "#10b981"  # Emerald
        score_text = "EXCELLENT"
    elif health_score >= 70:
        score_color = "#f59e0b"  # Amber
        score_text = "NEEDS ATTENTION"
    else:
        score_color = "#ef4444"  # Rose
        score_text = "CRITICAL / CORRUPTED"

    # Encode the matplotlib plot to base64
    plot_base64 = ""
    if os.path.exists(plot_path):
        try:
            with open(plot_path, "rb") as image_file:
                plot_base64 = base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            print(f"Error encoding plot to HTML: {str(e)}")

    # Generate issue table rows
    table_rows = []
    for issue in results.get("all_issues", []):
        sev = issue["severity"]
        if sev == "CRITICAL":
            badge_class = "badge-critical"
        elif sev == "ERROR":
            badge_class = "badge-error"
        else:
            badge_class = "badge-warning"
            
        row = f"""
        <tr>
            <td style="font-weight: 600;">{issue['file']}</td>
            <td>{issue['patient_id']}</td>
            <td><span class="badge {badge_class}">{sev}</span></td>
            <td><strong>{issue['issue_type']}</strong></td>
            <td><code class="ann-id">{issue['annotation_id']}</code></td>
            <td style="color: #cbd5e1; font-size: 0.9rem;">{issue['details']}</td>
        </tr>
        """
        table_rows.append(row)

    if not table_rows:
        table_rows.append("""
        <tr>
            <td colspan="6" style="text-align: center; padding: 3rem; color: #10b981; font-weight: bold; font-size: 1.2rem;">
                🎉 No issues detected! All medical annotations passed validation successfully.
            </td>
        </tr>
        """)
        
    table_rows_html = "\n".join(table_rows)

    # HTML Template
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Medical AI Data Quality Report</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-color: #0b0f19;
            --card-bg: rgba(22, 28, 45, 0.7);
            --border-color: rgba(255, 255, 255, 0.08);
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --accent-primary: #6366f1;
            --accent-secondary: #06b6d4;
            --success: #10b981;
            --warning: #f59e0b;
            --error: #ef4444;
            --critical: #7f1d1d;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-primary);
            line-height: 1.6;
            padding: 2rem 1.5rem;
            background-image: 
                radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.15) 0px, transparent 50%),
                radial-gradient(at 100% 0%, rgba(6, 182, 212, 0.15) 0px, transparent 50%);
            background-attachment: fixed;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}

        header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 2.5rem;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 1.5rem;
        }}

        .logo-section h1 {{
            font-size: 2.2rem;
            font-weight: 800;
            background: linear-gradient(135deg, #f8fafc 30%, #94a3b8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.03em;
        }}

        .logo-section p {{
            color: var(--text-secondary);
            font-size: 1rem;
            margin-top: 0.25rem;
        }}

        .health-score-container {{
            display: flex;
            align-items: center;
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            padding: 0.75rem 1.5rem;
            border-radius: 16px;
            backdrop-filter: blur(12px);
        }}

        .health-score-circle {{
            width: 50px;
            height: 50px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 1.1rem;
            margin-right: 1rem;
            box-shadow: 0 0 15px rgba(255, 255, 255, 0.05);
        }}

        .grid-4 {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }}

        .card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 20px;
            padding: 1.5rem;
            backdrop-filter: blur(12px);
            box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
            transition: transform 0.2s ease, border-color 0.2s ease;
        }}

        .card:hover {{
            transform: translateY(-4px);
            border-color: rgba(255, 255, 255, 0.15);
        }}

        .card-label {{
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--text-secondary);
            font-weight: 600;
        }}

        .card-value {{
            font-size: 2.4rem;
            font-weight: 800;
            margin: 0.5rem 0;
            letter-spacing: -0.02em;
        }}

        .card-desc {{
            font-size: 0.85rem;
            color: var(--text-secondary);
        }}

        .visual-section {{
            display: grid;
            grid-template-columns: 1fr;
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }}

        @media (min-width: 1024px) {{
            .visual-section {{
                grid-template-columns: 1fr;
            }}
        }}

        .chart-card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 24px;
            padding: 2rem;
            text-align: center;
            backdrop-filter: blur(12px);
            box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
        }}

        .chart-card h2 {{
            font-size: 1.4rem;
            font-weight: 700;
            margin-bottom: 1.5rem;
            text-align: left;
        }}

        .chart-image {{
            max-width: 100%;
            height: auto;
            border-radius: 12px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.3);
            border: 1px solid rgba(255,255,255,0.05);
        }}

        .table-section {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 24px;
            padding: 2rem;
            backdrop-filter: blur(12px);
            box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
            overflow: hidden;
            margin-bottom: 2.5rem;
        }}

        .table-section h2 {{
            font-size: 1.4rem;
            font-weight: 700;
            margin-bottom: 1.5rem;
        }}

        .table-wrapper {{
            overflow-x: auto;
            border-radius: 12px;
            border: 1px solid var(--border-color);
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
            font-size: 0.95rem;
        }}

        th {{
            background: rgba(255, 255, 255, 0.03);
            padding: 1rem 1.25rem;
            color: var(--text-primary);
            font-weight: 700;
            border-bottom: 1px solid var(--border-color);
        }}

        td {{
            padding: 1rem 1.25rem;
            border-bottom: 1px solid var(--border-color);
            color: var(--text-primary);
        }}

        tr:last-child td {{
            border-bottom: none;
        }}

        tr:hover td {{
            background: rgba(255, 255, 255, 0.01);
        }}

        /* Badges */
        .badge {{
            display: inline-flex;
            align-items: center;
            padding: 0.25rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }}

        .badge-critical {{
            background-color: rgba(239, 68, 68, 0.15);
            color: #f87171;
            border: 1px solid rgba(239, 68, 68, 0.3);
        }}

        .badge-error {{
            background-color: rgba(244, 63, 94, 0.15);
            color: #fb7185;
            border: 1px solid rgba(244, 63, 94, 0.3);
        }}

        .badge-warning {{
            background-color: rgba(245, 158, 11, 0.15);
            color: #fbbf24;
            border: 1px solid rgba(245, 158, 11, 0.3);
        }}

        .ann-id {{
            background: rgba(255, 255, 255, 0.06);
            padding: 0.2rem 0.5rem;
            border-radius: 6px;
            font-family: monospace;
            font-size: 0.85rem;
            color: var(--accent-secondary);
        }}

        footer {{
            text-align: center;
            padding: 3rem 0;
            border-top: 1px solid var(--border-color);
            margin-top: 2rem;
        }}

        .footer-quote {{
            font-style: italic;
            color: var(--text-secondary);
            font-size: 1.1rem;
            font-weight: 500;
            margin-bottom: 0.5rem;
        }}

        .footer-credit {{
            color: var(--text-secondary);
            font-size: 0.8rem;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="logo-section">
                <h1>🩺 Medical AI Data Validator</h1>
                <p>Automated Annotation Quality Assurance Pipeline Report</p>
            </div>
            <div class="health-score-container">
                <div class="health-score-circle" style="background-color: rgba({int(health_score*2.55) if health_score<50 else 16}, {int(health_score*2.55) if health_score>=50 else 185}, 129, 0.15); border: 2px solid {score_color}; color: {score_color};">
                    {int(health_score)}%
                </div>
                <div>
                    <div style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-secondary); font-weight: 700;">Dataset Health Score</div>
                    <div style="font-weight: 700; color: {score_color}; font-size: 0.95rem;">{score_text}</div>
                </div>
            </div>
        </header>

        <!-- Metric Summary Cards -->
        <section class="grid-4">
            <div class="card">
                <div class="card-label">Total Files Processed</div>
                <div class="card-value">{total}</div>
                <div class="card-desc">JSON metadata packages scanned</div>
            </div>
            <div class="card">
                <div class="card-label">Clean / Valid Files</div>
                <div class="card-value" style="color: var(--success);">{valid}</div>
                <div class="card-desc">Passed all validation rules</div>
            </div>
            <div class="card">
                <div class="card-label">Corrupted / Invalid Files</div>
                <div class="card-value" style="color: var(--error);">{invalid}</div>
                <div class="card-desc">Contained validation failures</div>
            </div>
            <div class="card">
                <div class="card-label">Total Issues Logged</div>
                <div class="card-value" style="color: var(--warning);">{critical_count + error_count + warning_count}</div>
                <div class="card-desc">Critical: {critical_count} | Errors: {error_count} | Warnings: {warning_count}</div>
            </div>
        </section>

        <!-- Visual Analytics Section -->
        {f'''
        <section class="visual-section">
            <div class="chart-card">
                <h2>📊 Diagnostic Data Visualizations</h2>
                <img src="data:image/png;base64,{plot_base64}" alt="Data Quality Charts" class="chart-image">
            </div>
        </section>
        ''' if plot_base64 else ''}

        <!-- Error Log Table Section -->
        <section class="table-section">
            <h2>📋 Detailed Issue Resolution Logs</h2>
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>File Name</th>
                            <th>Patient ID</th>
                            <th>Severity</th>
                            <th>Issue Type</th>
                            <th>Annotation ID</th>
                            <th>Detailed Description</th>
                        </tr>
                    </thead>
                    <tbody>
                        {table_rows_html}
                    </tbody>
                </table>
            </div>
        </section>

        <footer>
            <p class="footer-quote">"I don't enter data manually; I write the automation that validates the quality of incoming data."</p>
            <p class="footer-credit">Medical AI Data Quality Assurance Tool • Created automatically for pipeline validation</p>
        </footer>
    </div>
</body>
</html>
"""
    
    # Save the report
    with open(output_report_path, "w", encoding="utf-8") as f:
        f.write(html_content)
