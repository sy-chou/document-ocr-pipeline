import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

# The 3-Stage Data Lifecycle
RAW_IMAGES_DIR = os.path.join(DATA_DIR, "01_raw_images")
RAW_OCR_DIR = os.path.join(DATA_DIR, "02_raw_ocr_txt")
PROOFREAD_DIR = os.path.join(DATA_DIR, "03_proofread_txt")

RESULTS_DIR = os.path.join(BASE_DIR, "results")
