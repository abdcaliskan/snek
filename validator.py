# Medical AI Data Validator - Validation Engine
# Everything in English as requested.

import os
import json
import argparse
from typing import Dict, List, Any, Tuple
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

# Import schema definitions
from schema import (
    ALLOWED_LABELS,
    ALLOWED_MODALITIES,
    REQUIRED_ROOT_FIELDS,
    REQUIRED_DIMENSION_FIELDS,
    REQUIRED_ANNOTATION_FIELDS,
    SEVERITY_CRITICAL,
    SEVERITY_ERROR,
    SEVERITY_WARNING
)

console = Console()

class MedicalDataValidator:
    def __init__(self):
        self.results = {
            "summary": {
                "total_files": 0,
                "valid_files": 0,
                "invalid_files": 0,
                "critical_count": 0,
                "error_count": 0,
                "warning_count": 0,
                "label_distribution": {},
                "issue_type_distribution": {}
            },
            "files": {},
            "all_issues": []
        }

    def log_issue(self, file_path: str, patient_id: str, item_type: str, issue_type: str, severity: str, details: str, annotation_id: str = "N/A"):
        issue = {
            "file": os.path.basename(file_path),
            "patient_id": patient_id or "Unknown",
            "item_type": item_type,
            "issue_type": issue_type,
            "severity": severity,
            "details": details,
            "annotation_id": annotation_id
        }
        self.results["all_issues"].append(issue)
        
        # Update summary counts
        if severity == SEVERITY_CRITICAL:
            self.results["summary"]["critical_count"] += 1
        elif severity == SEVERITY_ERROR:
            self.results["summary"]["error_count"] += 1
        elif severity == SEVERITY_WARNING:
            self.results["summary"]["warning_count"] += 1

        # Update issue type distribution
        dist = self.results["summary"]["issue_type_distribution"]
        dist[issue_type] = dist.get(issue_type, 0) + 1

    def validate_file(self, file_path: str) -> Dict[str, Any]:
        self.results["summary"]["total_files"] += 1
        file_issues = []
        patient_id = "Unknown"
        
        # Load JSON file
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            self.log_issue(file_path, patient_id, "File", "Unparsable JSON", SEVERITY_CRITICAL, f"JSON syntax error: {str(e)}")
            self.results["files"][file_path] = {"valid": False, "issues": [{"severity": SEVERITY_CRITICAL, "message": "Unparsable JSON"}]}
            self.results["summary"]["invalid_files"] += 1
            return {"valid": False}
        except Exception as e:
            self.log_issue(file_path, patient_id, "File", "Read Error", SEVERITY_CRITICAL, f"Failed to read file: {str(e)}")
            self.results["files"][file_path] = {"valid": False, "issues": [{"severity": SEVERITY_CRITICAL, "message": "File read error"}]}
            self.results["summary"]["invalid_files"] += 1
            return {"valid": False}

        # 1. Validate Root Fields
        has_critical = False
        patient_id = data.get("patient_id", "Unknown")
        
        for field, field_type in REQUIRED_ROOT_FIELDS.items():
            if field not in data:
                self.log_issue(file_path, patient_id, "Root", "Missing Field", SEVERITY_CRITICAL, f"Root field '{field}' is missing.")
                has_critical = True
            elif not isinstance(data[field], field_type):
                self.log_issue(file_path, patient_id, "Root", "Type Mismatch", SEVERITY_CRITICAL, f"Root field '{field}' must be {field_type.__name__}, got {type(data[field]).__name__}.")
                has_critical = True

        if has_critical:
            self.results["files"][file_path] = {"valid": False, "issues": [{"severity": SEVERITY_CRITICAL, "message": "Missing or malformed root fields"}]}
            self.results["summary"]["invalid_files"] += 1
            return {"valid": False}

        # 2. Check Modality / Scan Type
        scan_type = data.get("scan_type", "Unknown")
        if scan_type not in ALLOWED_MODALITIES:
            self.log_issue(
                file_path, patient_id, "Root", "Non-Standard Modality", 
                SEVERITY_WARNING, f"Scan type '{scan_type}' is not in standard list: {list(ALLOWED_MODALITIES)}"
            )

        # 3. Check Image Dimensions
        dimensions = data.get("image_dimensions", {})
        width = dimensions.get("width")
        height = dimensions.get("height")
        
        for dim, dim_type in REQUIRED_DIMENSION_FIELDS.items():
            if dim not in dimensions:
                self.log_issue(file_path, patient_id, "Dimensions", "Missing Field", SEVERITY_CRITICAL, f"Image dimension '{dim}' is missing.")
                has_critical = True
            elif not isinstance(dimensions[dim], dim_type):
                self.log_issue(file_path, patient_id, "Dimensions", "Type Mismatch", SEVERITY_CRITICAL, f"Image dimension '{dim}' must be int, got {type(dimensions[dim]).__name__}.")
                has_critical = True
            elif dimensions[dim] <= 0:
                self.log_issue(file_path, patient_id, "Dimensions", "Invalid Value", SEVERITY_CRITICAL, f"Image dimension '{dim}' must be greater than 0, got {dimensions[dim]}.")
                has_critical = True

        if has_critical:
            self.results["files"][file_path] = {"valid": False, "issues": [{"severity": SEVERITY_CRITICAL, "message": "Invalid image dimensions"}]}
            self.results["summary"]["invalid_files"] += 1
            return {"valid": False}

        # 4. Check Annotations
        annotations = data.get("annotations", [])
        file_valid = True
        
        for idx, ann in enumerate(annotations):
            ann_id = ann.get("annotation_id", f"idx_{idx}")
            
            # Check fields
            ann_has_error = False
            for field, field_types in REQUIRED_ANNOTATION_FIELDS.items():
                if field not in ann:
                    self.log_issue(file_path, patient_id, f"Annotation ({ann_id})", "Missing Field", SEVERITY_ERROR, f"Field '{field}' is missing in annotation.", ann_id)
                    ann_has_error = True
                elif not isinstance(ann[field], field_types):
                    # Handle multiple allowed types (e.g. confidence float or int)
                    types_names = [t.__name__ for t in field_types] if isinstance(field_types, tuple) else field_types.__name__
                    self.log_issue(file_path, patient_id, f"Annotation ({ann_id})", "Type Mismatch", SEVERITY_ERROR, f"Field '{field}' must be {types_names}, got {type(ann[field]).__name__}.", ann_id)
                    ann_has_error = True

            if ann_has_error:
                file_valid = False
                continue

            # Validate Class Label
            label = ann.get("label")
            if label not in ALLOWED_LABELS:
                self.log_issue(file_path, patient_id, f"Annotation ({ann_id})", "Invalid Label", SEVERITY_ERROR, f"Label '{label}' is not in allowed vocabulary: {list(ALLOWED_LABELS)}", ann_id)
                file_valid = False
            else:
                # Track label distribution
                dist = self.results["summary"]["label_distribution"]
                dist[label] = dist.get(label, 0) + 1

            # Validate Bounding Box
            bbox = ann.get("bbox")
            if len(bbox) != 4:
                self.log_issue(file_path, patient_id, f"Annotation ({ann_id})", "Invalid Bbox Structure", SEVERITY_ERROR, f"Bounding box must contain exactly 4 coordinates [x, y, w, h], got {bbox}.", ann_id)
                file_valid = False
                continue

            x, y, w, h = bbox
            
            # Check degenerate box sizes
            if w <= 0 or h <= 0:
                self.log_issue(file_path, patient_id, f"Annotation ({ann_id})", "Degenerate BBox", SEVERITY_ERROR, f"Bounding box width ({w}) and height ({h}) must be positive.", ann_id)
                file_valid = False

            # Check out of bounds coordinates
            if x < 0 or y < 0:
                self.log_issue(file_path, patient_id, f"Annotation ({ann_id})", "Out of Bounds", SEVERITY_ERROR, f"Bounding box coordinates x ({x}) and y ({y}) cannot be negative.", ann_id)
                file_valid = False

            if width and height:
                if x + w > width:
                    self.log_issue(file_path, patient_id, f"Annotation ({ann_id})", "Out of Bounds", SEVERITY_ERROR, f"Bounding box exceeds image width limits: x + width ({x + w}) > image width ({width}).", ann_id)
                    file_valid = False
                if y + h > height:
                    self.log_issue(file_path, patient_id, f"Annotation ({ann_id})", "Out of Bounds", SEVERITY_ERROR, f"Bounding box exceeds image height limits: y + height ({y + h}) > image height ({height}).", ann_id)
                    file_valid = False

            # Check Confidence Warning
            confidence = ann.get("confidence", 1.0)
            if confidence < 0.5:
                self.log_issue(file_path, patient_id, f"Annotation ({ann_id})", "Low Confidence", SEVERITY_WARNING, f"Annotation confidence is low: {confidence}.", ann_id)

            # Check Annotator Warnings
            annotator = ann.get("annotator_id", "")
            if not annotator or annotator == "N/A" or annotator.lower() == "unknown":
                self.log_issue(file_path, patient_id, f"Annotation ({ann_id})", "Missing Annotator ID", SEVERITY_WARNING, f"Annotator ID is missing or generic.", ann_id)

        # Update file metrics
        self.results["files"][file_path] = {
            "valid": file_valid,
            "patient_id": patient_id,
            "scan_type": scan_type,
            "annotations_count": len(annotations)
        }
        
        if file_valid:
            self.results["summary"]["valid_files"] += 1
        else:
            self.results["summary"]["invalid_files"] += 1
            
        return {"valid": file_valid}

    def validate_directory(self, dir_path: str):
        if not os.path.isdir(dir_path):
            console.print(f"[bold red]Error: '{dir_path}' is not a valid directory.[/bold red]")
            return

        json_files = [os.path.join(dir_path, f) for f in os.listdir(dir_path) if f.endswith('.json')]
        if not json_files:
            console.print(f"[bold yellow]Warning: No JSON files found in '{dir_path}'.[/bold yellow]")
            return

        with console.status("[bold blue]Scanning and validating medical annotations..."):
            for file_path in json_files:
                self.validate_file(file_path)

    def print_terminal_summary(self):
        summary = self.results["summary"]
        total = summary["total_files"]
        valid = summary["valid_files"]
        invalid = summary["invalid_files"]
        
        console.print("\n")
        console.print(Panel.fit("[bold green]Medical AI Data Validator - Execution Summary[/bold green]", subtitle="Garbage In, Garbage Out Prevention"))
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Metric", style="dim")
        table.add_column("Value", justify="right")
        
        table.add_row("Total JSON Files Checked", str(total))
        table.add_row("Valid Annotation Files", f"[green]{valid} ({valid/total*100:.1f}%)[/green]" if total else "0")
        table.add_row("Corrupted Annotation Files", f"[red]{invalid} ({invalid/total*100:.1f}%)[/red]" if total else "0")
        table.add_row("Critical Failures Identified", f"[bold red]{summary['critical_count']}[/bold red]")
        table.add_row("BBox/Label Errors Found", f"[red]{summary['error_count']}[/red]")
        table.add_row("Data Warnings Raised", f"[yellow]{summary['warning_count']}[/yellow]")
        
        console.print(table)

        if self.results["all_issues"]:
            console.print("\n[bold red]Recent Issues Logged (Max 10 shown):[/bold red]")
            issue_table = Table(show_header=True, header_style="bold red")
            issue_table.add_column("File", style="bold")
            issue_table.add_column("Severity")
            issue_table.add_column("Issue Type")
            issue_table.add_column("Description")
            
            for issue in self.results["all_issues"][:10]:
                sev_color = "red" if issue["severity"] == SEVERITY_ERROR else ("bold red" if issue["severity"] == SEVERITY_CRITICAL else "yellow")
                issue_table.add_row(
                    issue["file"], 
                    f"[{sev_color}]{issue['severity']}[/{sev_color}]", 
                    issue["issue_type"], 
                    issue["details"]
                )
            console.print(issue_table)
            if len(self.results["all_issues"]) > 10:
                console.print(f"[dim]... and {len(self.results['all_issues']) - 10} more issues. See HTML report for details.[/dim]")


def main():
    parser = argparse.ArgumentParser(description="Automated Annotation Validator for Medical AI Pipelines")
    parser.add_argument("path", help="Path to a JSON file or directory containing annotation files")
    parser.add_argument("--report", help="Output path for the HTML Quality Report", default="data_quality_report.html")
    parser.add_argument("--plot", help="Output path for the Matplotlib visualization plot", default="data_quality_plot.png")
    
    args = parser.parse_args()
    
    validator = MedicalDataValidator()
    
    if os.path.isdir(args.path):
        validator.validate_directory(args.path)
    elif os.path.isfile(args.path):
        validator.validate_file(args.path)
    else:
        console.print(f"[bold red]Error: Path '{args.path}' does not exist.[/bold red]")
        return
        
    validator.print_terminal_summary()
    
    # Generate Plots
    try:
        from visualizer import generate_charts
        generate_charts(validator.results, args.plot)
        console.print(f"[bold green][SUCCESS] Plot generated successfully at {args.plot}[/bold green]")
    except Exception as e:
        console.print(f"[bold yellow]Warning: Failed to generate visualization plot: {str(e)}[/bold yellow]")
        
    # Generate HTML Report
    try:
        from report_generator import generate_html_report
        generate_html_report(validator.results, args.report, args.plot)
        console.print(f"[bold green][SUCCESS] HTML Data Quality Report generated successfully at {args.report}[/bold green]")
    except Exception as e:
        console.print(f"[bold red]Error: Failed to generate HTML report: {str(e)}[/bold red]")


if __name__ == "__main__":
    main()
