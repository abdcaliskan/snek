# Medical AI Data Validator 🩺

An automated annotation quality assurance script for medical image analysis pipelines (MRI/CT/XRAY).

> "I don't enter data manually; I write the automation that validates the quality of incoming data."

## Why This Project?
In medical AI development, the biggest bottleneck is human annotation error. If radiologists or labelers enter corrupted or incomplete data, the model will learn incorrect information (Garbage In, Garbage Out). 

The **Medical AI Data Validator** parses JSON format annotations, identifies coordinate bugs, unrecognized classes, and missing metrics, and compiles a premium, self-contained diagnostic data quality report along with statistics charts.

---

## Key Features

1. **Syntax & Structure Validation**: Identifies broken or unparsable JSON configurations and verifies the existence of essential metadata (e.g., `patient_id`, `study_instance_uid`, and `image_dimensions`).
2. **Medical Modality Verifications**: Alerts if non-standard modalities (other than MRI, CT, XRAY, PET, Ultrasound) are defined.
3. **Classification Taxonomy Check**: Validates labels against a controlled vocabulary (e.g., `tumor`, `lesion`, `cyst`, `fracture`, `healthy`, `calcification`, `hemorrhage`, `nodule`).
4. **Strict Bounding Box Sanity Checking**:
   - Detects out-of-bounds coordinates (where annotations exceed scan pixel width/height).
   - Detects negative coordinate values.
   - Detects degenerate bounding boxes (where box width or height $\le 0$).
5. **Warning Threshold Flags**:
   - Low confidence labels (confidence $< 0.50$).
   - Missing annotator credentials.
6. **Executive Quality Reports**:
   - Generates a dark-themed HTML interactive report that integrates all warning/error listings and is portable.
   - Generates an executive summary chart plot summarizing annotations quality.

---

## Installation & Setup

1. Clone this repository:
   ```bash
   git clone https://github.com/abdcaliskan/snek.git
   cd snek
   ```

2. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```

---

## How to Run

### 1. Generate Mock Test Data
The repository includes a script that automatically generates a suite of valid and corrupted JSON annotations (negative coordinates, out of boundary boxes, invalid labels, unparsable formats):
```bash
python generate_mock_data.py
```
This generates a folder named `mock_data/` containing 10 test case scans.

### 2. Run the Validator Scan
Execute the validator script by passing the folder/file path, output report name, and plot image path:
```bash
python validator.py mock_data --report data_quality_report.html --plot data_quality_plot.png
```

### 3. Run Unit Tests
To verify the individual validation engine rules:
```bash
python -m pytest tests/
```

---

## Diagnostic Output Chart

The tool automatically compiles an executive overview plot highlighting the health of your dataset:

![Data Quality Diagnostic Plot](data_quality_plot.png)

## Interactive HTML Report Preview

When execution finishes, check out the generated `data_quality_report.html`. It contains:
- Executive Summary KPI Cards (Total scans, error rates, valid ratios).
- Dataset health status metrics (Red/Yellow/Green rating).
- Embedded interactive table showing exact file, classification category, coordinate issues, and annotator details.
