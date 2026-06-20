import os
from PIL import Image, ImageDraw

try:
    from src import config
except ModuleNotFoundError:
    import config


def setup_directories():
    for d in [config.RAW_IMAGES_DIR, config.RAW_OCR_DIR, config.PROOFREAD_DIR, config.RESULTS_DIR]:
        os.makedirs(d, exist_ok=True)


def generate_mock_image():
    """Generates a safe blank image simulating a scanned document for Phase 1."""
    img = Image.new("RGB", (800, 400), color="white")
    canvas = ImageDraw.Draw(img)
    canvas.text(
        (50, 50), "Mock Field Note Content\nMain ID 262 to MC: Text observation.", fill="black")
    img.save(os.path.join(config.RAW_IMAGES_DIR, "image_0055.png"))


def generate_mock_proofread_file():
    """Generates a mock human-validated text file with the 9-line template for Phase 3."""
    content = (
        "G-859 (upper half)\n"
        "17-3-59\n"
        "Hse. 9\n"
        "MC\n"
        "77, 83, 89\n"
        "262, 407\n"
        "gwo hwa, bai-bai\n"
        "瓦屋, 上莊\n"
        "262 to MC: When a woman has a boy, the first chicken she eats is a hen. This represents the idea that a boy will certainly marry a girl.\n\n"
        "[End of Index]"
    )
    with open(os.path.join(config.PROOFREAD_DIR, "image_0055_proofread.txt"), "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    setup_directories()
    generate_mock_image()
    generate_mock_proofread_file()
    print("[SIMULATION] Mock directories, images, and proofread files generated safely.")
