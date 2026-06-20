import os
import pytesseract
from PIL import Image

try:
    from src import config
except ModuleNotFoundError:
    import config


def run_ocr_pipeline():
    print("[PHASE 1] Initializing OCR Digitization Engine...")

    for filename in sorted(os.listdir(config.RAW_IMAGES_DIR)):
        if not filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            continue

        image_path = os.path.join(config.RAW_IMAGES_DIR, filename)
        output_filename = filename.rsplit('.', 1)[0] + "_raw.txt"
        output_path = os.path.join(config.RAW_OCR_DIR, output_filename)

        try:
            # Extract text using Tesseract
            text = pytesseract.image_to_string(Image.open(image_path))

            # Save messy raw output for human review
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"  -> Successfully digitized: {filename}")

        except Exception as e:
            print(
                f"  -> Error processing {filename}. Is Tesseract installed on your system?")

    print("[PHASE 1] Raw digitization complete. Files ready for human-in-the-loop validation.")


if __name__ == "__main__":
    run_ocr_pipeline()
