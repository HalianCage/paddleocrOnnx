import os
import tempfile
from pathlib import Path
import pdf2image as pi
from utils import load_config
from engine import Detector, Recognizer, run_ocr

def extract_text_with_location(pdf_path):
    """
    pdf_images: iterable of PIL Images (one per page)
    returns: list of dicts with text, bbox, page
    """

    images = pi.convert_from_path(pdf_path, dpi=200)

    cfg = load_config('config.yaml')
    detector = Detector(cfg)
    recognizer = Recognizer(cfg)

    extracted_text_with_location = []

    # Create a temp directory once
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        for page_num, page_image in enumerate(images):

            # ---- 1️⃣ Save page image temporarily ----
            img_path = tmpdir / f"page_{page_num}.png"
            page_image.save(img_path)

            # ---- 2️⃣ Run OCR ----
            results = run_ocr(
                str(img_path),
                det=True,
                rec=True,
                detector=detector,
                recognizer=recognizer
            )

            # ---- 3️⃣ Parse OCR output ----
            for r in results:
                text = r.text.strip()
                if not text:
                    continue

                box = r.box  # numpy array: [[x,y], ...]

                x_coords = [p[0] for p in box]
                y_coords = [p[1] for p in box]

                x_min = min(x_coords)
                y_min = min(y_coords)
                x_max = max(x_coords)
                y_max = max(y_coords)

                extracted_text_with_location.append({
                    "text": text,
                    "bbox": (
                        x_min - 2,
                        y_min - 2,
                        x_max + 2,
                        y_max + 2
                    ),
                    "page": page_num
                })

            # (No manual cleanup needed — temp dir handles it)

    return extracted_text_with_location


result = extract_text_with_location(r"D:\Personal Projects\Chinese-CAD-Translation-Tool-Other-Files\input_pdfs\AC_Drawing_Vector.pdf")

print("output: ", result)