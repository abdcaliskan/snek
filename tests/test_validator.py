# Medical AI Data Validator - Unit Tests
# Everything in English as requested.

import os
import json
import tempfile
import pytest
from validator import MedicalDataValidator
from schema import SEVERITY_CRITICAL, SEVERITY_ERROR, SEVERITY_WARNING

@pytest.fixture
def temp_json_file():
    """Helper fixture to create temporary json files for testing."""
    temp_files = []
    
    def _create(data):
        f = tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w", encoding="utf-8")
        json.dump(data, f)
        f.close()
        temp_files.append(f.name)
        return f.name

    yield _create

    # Clean up temp files after test execution
    for path in temp_files:
        if os.path.exists(path):
            os.remove(path)

def test_valid_annotation(temp_json_file):
    valid_data = {
        "patient_id": "PAT-999",
        "study_instance_uid": "1.2.3.4.5.6.7",
        "scan_type": "MRI",
        "image_dimensions": {
            "width": 512,
            "height": 512
        },
        "annotations": [
            {
                "annotation_id": "ann_001",
                "label": "tumor",
                "bbox": [100, 100, 50, 50],
                "confidence": 0.95,
                "annotator_id": "doc_01"
            }
        ]
    }
    file_path = temp_json_file(valid_data)
    
    validator = MedicalDataValidator()
    res = validator.validate_file(file_path)
    
    assert res["valid"] is True
    assert validator.results["summary"]["error_count"] == 0
    assert validator.results["summary"]["critical_count"] == 0

def test_invalid_label(temp_json_file):
    invalid_label_data = {
        "patient_id": "PAT-999",
        "study_instance_uid": "1.2.3.4.5.6.7",
        "scan_type": "MRI",
        "image_dimensions": {
            "width": 512,
            "height": 512
        },
        "annotations": [
            {
                "annotation_id": "ann_001",
                "label": "unknown_disease_type",  # Invalid
                "bbox": [100, 100, 50, 50],
                "confidence": 0.95,
                "annotator_id": "doc_01"
            }
        ]
    }
    file_path = temp_json_file(invalid_label_data)
    
    validator = MedicalDataValidator()
    res = validator.validate_file(file_path)
    
    assert res["valid"] is False
    assert validator.results["summary"]["error_count"] == 1
    assert validator.results["all_issues"][0]["issue_type"] == "Invalid Label"

def test_negative_coordinates(temp_json_file):
    neg_coords_data = {
        "patient_id": "PAT-999",
        "study_instance_uid": "1.2.3.4.5.6.7",
        "scan_type": "CT",
        "image_dimensions": {
            "width": 512,
            "height": 512
        },
        "annotations": [
            {
                "annotation_id": "ann_001",
                "label": "lesion",
                "bbox": [-10, 100, 50, 50],  # Negative x coordinate
                "confidence": 0.95,
                "annotator_id": "doc_01"
            }
        ]
    }
    file_path = temp_json_file(neg_coords_data)
    
    validator = MedicalDataValidator()
    res = validator.validate_file(file_path)
    
    assert res["valid"] is False
    assert validator.results["summary"]["error_count"] == 1
    assert validator.results["all_issues"][0]["issue_type"] == "Out of Bounds"

def test_out_of_bounds_dimensions(temp_json_file):
    out_of_bounds_data = {
        "patient_id": "PAT-999",
        "study_instance_uid": "1.2.3.4.5.6.7",
        "scan_type": "CT",
        "image_dimensions": {
            "width": 512,
            "height": 512
        },
        "annotations": [
            {
                "annotation_id": "ann_001",
                "label": "lesion",
                "bbox": [400, 400, 150, 50],  # 400 + 150 = 550 > 512
                "confidence": 0.95,
                "annotator_id": "doc_01"
            }
        ]
    }
    file_path = temp_json_file(out_of_bounds_data)
    
    validator = MedicalDataValidator()
    res = validator.validate_file(file_path)
    
    assert res["valid"] is False
    assert validator.results["summary"]["error_count"] == 1
    assert validator.results["all_issues"][0]["issue_type"] == "Out of Bounds"

def test_degenerate_bbox(temp_json_file):
    degenerate_data = {
        "patient_id": "PAT-999",
        "study_instance_uid": "1.2.3.4.5.6.7",
        "scan_type": "MRI",
        "image_dimensions": {
            "width": 512,
            "height": 512
        },
        "annotations": [
            {
                "annotation_id": "ann_001",
                "label": "tumor",
                "bbox": [100, 100, 0, 50],  # Width is 0
                "confidence": 0.95,
                "annotator_id": "doc_01"
            }
        ]
    }
    file_path = temp_json_file(degenerate_data)
    
    validator = MedicalDataValidator()
    res = validator.validate_file(file_path)
    
    assert res["valid"] is False
    assert validator.results["summary"]["error_count"] == 1
    assert validator.results["all_issues"][0]["issue_type"] == "Degenerate BBox"

def test_missing_root_fields(temp_json_file):
    missing_data = {
        "study_instance_uid": "1.2.3.4.5.6.7",
        "scan_type": "MRI",
        "image_dimensions": {
            "width": 512,
            "height": 512
        }
        # missing patient_id & annotations
    }
    file_path = temp_json_file(missing_data)
    
    validator = MedicalDataValidator()
    res = validator.validate_file(file_path)
    
    assert res["valid"] is False
    assert validator.results["summary"]["critical_count"] > 0
