from pathlib import Path
import json
import re 

import cv2 
import numpy as np
import pytesseract
from pytesseract import Output 
#implement image preprocesing 
def preprocess_image(image_path:str)->np.ndarray:
    image = cv2.imread(image_path)

    if image is None:
        raise ValueError(f"Cannot read image: {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    _, processed = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    return processed
# implement extract text and confidence scores 
def extract_text(image: np.ndarray) -> dict:

    data = pytesseract.image_to_data(
        image,
        output_type=Output.DICT,
        config="--psm 6"
    )

    words = []
    confidences = []
    lines = {}

    for i, word in enumerate(data["text"]):

        word = word.strip()
        confidence = float(data["conf"][i])

        if word and confidence >= 0:

            words.append(word)
            confidences.append(confidence)

            line_id = (
                data["block_num"][i],
                data["par_num"][i],
                data["line_num"][i]
            )

            lines.setdefault(line_id, []).append(word)

    text = "\n".join(
        " ".join(line) for line in lines.values()
    )

    average_confidence = (
        sum(confidences) / len(confidences)
        if confidences else 0.0
    )

    return {
        "raw_text": text,
        "average_confidence": round(average_confidence, 2),
        "text_detected": bool(words)
    }
#extracty individual feilds using regex 
def extract_fields(text: str) -> dict:

    patterns = {
        "name": r"Name:[ \t]*([^\r\n]+)",
        "id_number": r"ID Number:[ \t]*([A-Z0-9-]+)",
        "date_of_birth": (
            r"Date of Birth:[ \t]*(\d{2}/\d{2}/\d{4})"
        ),
        "expiry_date": (
            r"Expiry Date:[ \t]*(\d{2}/\d{2}/\d{4})"
        )
    }

    fields = {}

    for field, pattern in patterns.items():

        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            fields[field] = match.group(1).strip()
        else:
            fields[field] = None

    return fields
#combine everything into one OCR ftool 
def analyse_document(image_path: str) -> dict:

    processed_image = preprocess_image(image_path)

    ocr_result = extract_text(processed_image)

    fields = extract_fields(ocr_result["raw_text"])

    return {
        "filename": Path(image_path).name,
        "raw_text": ocr_result["raw_text"],
        "average_confidence": ocr_result["average_confidence"],
        "text_detected": ocr_result["text_detected"],
        "fields": fields
    }

if __name__ == "__main__":

    folder = Path("data/synthetic")

    for image_path in sorted(folder.glob("*.png")):

        result = analyse_document(str(image_path))

        print(json.dumps(result, indent=4))