# Medical AI Data Validator - Visualizations
# Everything in English as requested.

import matplotlib.pyplot as plt
import os
from typing import Dict, Any

def generate_charts(results: Dict[str, Any], output_path: str = "data_quality_plot.png"):
    """
    Generates a diagnostic overview plot of the medical annotation dataset.
    Saves the image to output_path.
    """
    summary = results.get("summary", {})
    total = summary.get("total_files", 0)
    valid = summary.get("valid_files", 0)
    invalid = summary.get("invalid_files", 0)
    
    issue_dist = summary.get("issue_type_distribution", {})
    label_dist = summary.get("label_distribution", {})
    
    # Configure matplotlib style
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    
    # Create a 2x2 grid for subplots
    fig, axs = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle("Medical AI Annotation Data Quality Report Metrics", fontsize=16, fontweight='bold', color='#1a202c', y=0.98)
    
    # ----------------------------------------------------
    # Subplot 1: Dataset Validity Ratio (Pie Chart)
    # ----------------------------------------------------
    ax_pie = axs[0, 0]
    if total > 0:
        labels = ['Valid Annotations', 'Corrupted / Invalid']
        sizes = [valid, invalid]
        colors = ['#10b981', '#ef4444']  # Premium green & red
        explode = (0, 0.1) if invalid > 0 else (0, 0)
        
        ax_pie.pie(
            sizes, explode=explode, labels=labels, colors=colors,
            autopct=lambda p: '{:.1f}%\n({:.0f} files)'.format(p, p * total / 100),
            shadow=False, startangle=140, 
            textprops={'fontsize': 11, 'fontweight': 'bold', 'color': '#1a202c'}
        )
    else:
        ax_pie.text(0.5, 0.5, "No Data Evaluated", ha='center', va='center', fontsize=12)
    ax_pie.set_title("File Validation Status Summary", fontsize=12, fontweight='bold', pad=15)
    
    # ----------------------------------------------------
    # Subplot 2: Severity Distribution (Bar Chart)
    # ----------------------------------------------------
    ax_sev = axs[0, 1]
    sev_categories = ["Critical Failures", "BBox/Label Errors", "Data Warnings"]
    sev_counts = [summary.get("critical_count", 0), summary.get("error_count", 0), summary.get("warning_count", 0)]
    sev_colors = ["#7f1d1d", "#dc2626", "#eab308"] # Dark red, Red, Yellow
    
    bars = ax_sev.bar(sev_categories, sev_counts, color=sev_colors, width=0.5, edgecolor='#374151', linewidth=1)
    ax_sev.set_ylabel("Occurrences Count", fontsize=11, fontweight='bold')
    ax_sev.set_title("Issues Severity Count", fontsize=12, fontweight='bold', pad=15)
    
    # Add count labels on top of bars
    for bar in bars:
        height = bar.get_height()
        ax_sev.annotate(f'{height}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=10, fontweight='bold')
                    
    # ----------------------------------------------------
    # Subplot 3: Issue Type Distribution (Horizontal Bar)
    # ----------------------------------------------------
    ax_issues = axs[1, 0]
    if issue_dist:
        sorted_issues = sorted(issue_dist.items(), key=lambda x: x[1])
        issue_names = [x[0] for x in sorted_issues]
        issue_counts = [x[1] for x in sorted_issues]
        
        bars_h = ax_issues.barh(issue_names, issue_counts, color='#6366f1', edgecolor='#374151', linewidth=0.8) # Premium Indigo
        ax_issues.set_xlabel("Number of Occurrences", fontsize=11, fontweight='bold')
        ax_issues.set_title("Frequent Issue Types Detected", fontsize=12, fontweight='bold', pad=15)
        
        # Add labels at the end of horizontal bars
        for bar in bars_h:
            width = bar.get_width()
            ax_issues.annotate(f' {width}',
                        xy=(width, bar.get_y() + bar.get_height() / 2),
                        xytext=(3, 0),  # 3 points horizontal offset
                        textcoords="offset points",
                        ha='left', va='center', fontsize=10, fontweight='bold')
    else:
        ax_issues.text(0.5, 0.5, "No Issues Found 🎉", ha='center', va='center', fontsize=12, fontweight='bold', color='#10b981')
        ax_issues.set_title("Frequent Issue Types Detected", fontsize=12, fontweight='bold', pad=15)
        
    # ----------------------------------------------------
    # Subplot 4: Label Distribution (Bar Chart)
    # ----------------------------------------------------
    ax_labels = axs[1, 1]
    if label_dist:
        sorted_labels = sorted(label_dist.items(), key=lambda x: x[1], reverse=True)
        lbl_names = [x[0] for x in sorted_labels]
        lbl_counts = [x[1] for x in sorted_labels]
        
        bars_lbl = ax_labels.bar(lbl_names, lbl_counts, color='#06b6d4', edgecolor='#374151', linewidth=0.8) # Premium Cyan
        ax_labels.set_ylabel("Annotation Count", fontsize=11, fontweight='bold')
        ax_labels.set_title("Valid Label Class Frequency", fontsize=12, fontweight='bold', pad=15)
        ax_labels.tick_params(axis='x', rotation=30)
        
        for bar in bars_lbl:
            height = bar.get_height()
            ax_labels.annotate(f'{height}',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=10, fontweight='bold')
    else:
        ax_labels.text(0.5, 0.5, "No Valid Annotations", ha='center', va='center', fontsize=12)
        ax_labels.set_title("Valid Label Class Frequency", fontsize=12, fontweight='bold', pad=15)

    plt.tight_layout()
    
    # Ensure the parent directory for output exists
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
