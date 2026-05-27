# Medical AI Data Validator - Schema Definition
# Everything in English as requested.

ALLOWED_LABELS = {
    "tumor",
    "lesion",
    "cyst",
    "fracture",
    "healthy",
    "calcification",
    "hemorrhage",
    "nodule"
}

ALLOWED_MODALITIES = {
    "MRI",
    "CT",
    "XRAY",
    "PET",
    "US"  # Ultrasound
}

REQUIRED_ROOT_FIELDS = {
    "patient_id": str,
    "study_instance_uid": str,
    "scan_type": str,
    "image_dimensions": dict,
    "annotations": list
}

REQUIRED_DIMENSION_FIELDS = {
    "width": int,
    "height": int
}

REQUIRED_ANNOTATION_FIELDS = {
    "annotation_id": str,
    "label": str,
    "bbox": list,
    "confidence": (int, float),
    "annotator_id": str
}

# Severity categories
SEVERITY_CRITICAL = "CRITICAL"  # Missing files, unparsable JSON, missing essential fields
SEVERITY_ERROR = "ERROR"        # Out-of-bounds coords, width/height <= 0, invalid label
SEVERITY_WARNING = "WARNING"    # Missing annotator ID, low confidence (< 0.5), non-standard scan type
