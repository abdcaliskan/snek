# Medical AI Data Validator - Mock Data Generator
# Everything in English as requested.

import os
import json

def create_mock_data(output_dir="mock_data"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    # 1. VALID SCAN 1: Normal T1 Brain MRI
    scan_valid_1 = {
        "patient_id": "PAT-001",
        "study_instance_uid": "1.2.826.0.1.3680043.8.498.12345.1",
        "scan_type": "MRI",
        "image_dimensions": {
            "width": 512,
            "height": 512,
            "slices": 1
        },
        "annotations": [
            {
                "annotation_id": "ann_001",
                "label": "tumor",
                "bbox": [150, 210, 45, 55],  # x, y, w, h
                "confidence": 0.94,
                "annotator_id": "doc_01"
            },
            {
                "annotation_id": "ann_002",
                "label": "cyst",
                "bbox": [320, 100, 20, 20],
                "confidence": 0.88,
                "annotator_id": "doc_01"
            }
        ]
    }
    
    # 2. VALID SCAN 2: CT Thorax
    scan_valid_2 = {
        "patient_id": "PAT-002",
        "study_instance_uid": "1.2.826.0.1.3680043.8.498.12345.2",
        "scan_type": "CT",
        "image_dimensions": {
            "width": 512,
            "height": 512,
            "slices": 1
        },
        "annotations": [
            {
                "annotation_id": "ann_003",
                "label": "nodule",
                "bbox": [80, 150, 15, 18],
                "confidence": 0.79,
                "annotator_id": "doc_02"
            }
        ]
    }

    # 3. VALID SCAN 3: Healthy Scan
    scan_valid_3 = {
        "patient_id": "PAT-003",
        "study_instance_uid": "1.2.826.0.1.3680043.8.498.12345.3",
        "scan_type": "XRAY",
        "image_dimensions": {
            "width": 1024,
            "height": 1024,
            "slices": 1
        },
        "annotations": [
            {
                "annotation_id": "ann_004",
                "label": "healthy",
                "bbox": [0, 0, 1024, 1024],
                "confidence": 0.99,
                "annotator_id": "doc_03"
            }
        ]
    }

    # 4. CORRUPTED 1: Negative BBox Coordinates
    scan_corrupted_neg_coords = {
        "patient_id": "PAT-004",
        "study_instance_uid": "1.2.826.0.1.3680043.8.498.12345.4",
        "scan_type": "MRI",
        "image_dimensions": {
            "width": 512,
            "height": 512,
            "slices": 1
        },
        "annotations": [
            {
                "annotation_id": "ann_005",
                "label": "lesion",
                "bbox": [-10, 50, 30, 40],  # Negative x coordinate (ERROR)
                "confidence": 0.91,
                "annotator_id": "doc_01"
            }
        ]
    }

    # 5. CORRUPTED 2: Out of Image Bounds (Exceeds Dimensions)
    scan_corrupted_out_of_bounds = {
        "patient_id": "PAT-005",
        "study_instance_uid": "1.2.826.0.1.3680043.8.498.12345.5",
        "scan_type": "CT",
        "image_dimensions": {
            "width": 512,
            "height": 512,
            "slices": 1
        },
        "annotations": [
            {
                "annotation_id": "ann_006",
                "label": "hemorrhage",
                "bbox": [400, 420, 150, 100],  # 400 + 150 = 550 > 512 (ERROR)
                "confidence": 0.85,
                "annotator_id": "doc_02"
            }
        ]
    }

    # 6. CORRUPTED 3: Degenerate BBox (width <= 0)
    scan_corrupted_degenerate = {
        "patient_id": "PAT-006",
        "study_instance_uid": "1.2.826.0.1.3680043.8.498.12345.6",
        "scan_type": "MRI",
        "image_dimensions": {
            "width": 512,
            "height": 512,
            "slices": 1
        },
        "annotations": [
            {
                "annotation_id": "ann_007",
                "label": "tumor",
                "bbox": [100, 100, 0, 50],  # Width is 0 (ERROR)
                "confidence": 0.95,
                "annotator_id": "doc_01"
            }
        ]
    }

    # 7. CORRUPTED 4: Invalid Class Label (not in allowed list)
    scan_corrupted_invalid_label = {
        "patient_id": "PAT-007",
        "study_instance_uid": "1.2.826.0.1.3680043.8.498.12345.7",
        "scan_type": "MRI",
        "image_dimensions": {
            "width": 512,
            "height": 512,
            "slices": 1
        },
        "annotations": [
            {
                "annotation_id": "ann_008",
                "label": "alien_growth",  # Invalid classification (ERROR)
                "bbox": [120, 120, 40, 40],
                "confidence": 0.80,
                "annotator_id": "doc_04"
            }
        ]
    }

    # 8. CORRUPTED 5: Missing Essential Fields (no root patient_id & annotations block)
    scan_corrupted_missing_root = {
        # patient_id is missing (CRITICAL)
        "study_instance_uid": "1.2.826.0.1.3680043.8.498.12345.8",
        "scan_type": "CT",
        "image_dimensions": {
            "width": 512,
            "height": 512
            # slices is missing but not critical
        }
        # annotations is missing (CRITICAL)
    }

    # 9. CORRUPTED 6: Low Confidence & Missing Annotator ID
    scan_warnings_only = {
        "patient_id": "PAT-009",
        "study_instance_uid": "1.2.826.0.1.3680043.8.498.12345.9",
        "scan_type": "MRI_SAGITTAL",  # Non-standard scan type (WARNING)
        "image_dimensions": {
            "width": 512,
            "height": 512,
            "slices": 1
        },
        "annotations": [
            {
                "annotation_id": "ann_009",
                "label": "calcification",
                "bbox": [200, 200, 10, 10],
                "confidence": 0.35,  # Low confidence (WARNING)
                "annotator_id": ""   # Empty annotator ID (WARNING)
            }
        ]
    }

    # Save all files to output_dir
    files_to_create = {
        "scan_valid_1.json": scan_valid_1,
        "scan_valid_2.json": scan_valid_2,
        "scan_valid_3.json": scan_valid_3,
        "scan_corrupted_neg_coords.json": scan_corrupted_neg_coords,
        "scan_corrupted_out_of_bounds.json": scan_corrupted_out_of_bounds,
        "scan_corrupted_degenerate.json": scan_corrupted_degenerate,
        "scan_corrupted_invalid_label.json": scan_corrupted_invalid_label,
        "scan_corrupted_missing_root.json": scan_corrupted_missing_root,
        "scan_warnings_only.json": scan_warnings_only
    }
    
    for filename, content in files_to_create.items():
        with open(os.path.join(output_dir, filename), "w", encoding="utf-8") as f:
            json.dump(content, f, indent=4)
            
    # Also write one syntactically malformed JSON file
    with open(os.path.join(output_dir, "scan_corrupted_syntax_error.json"), "w", encoding="utf-8") as f:
        f.write('{\n  "patient_id": "PAT-010",\n  "study_instance_uid": "1.2.826.0.1.3680043.8.498.12345.10",\n  "scan_type": "CT",\n  "image_dimensions": {\n    "width": 512,\n    "height": 512\n  },\n  "annotations": [\n    {\n      "annotation_id": "ann_010",\n      "label": "tumor",\n      "bbox": [100, 100, 20, 20],\n      "confidence": 0.90,\n      "annotator_id": "doc_01"\n    }\n  \n}') # missing closing bracket for list and root json (CRITICAL)

    print(f"Mock dataset generated in '{output_dir}/' folder containing {len(files_to_create)+1} test cases.")

if __name__ == "__main__":
    create_mock_data()
