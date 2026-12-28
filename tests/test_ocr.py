import pytest 
import numpy as np 
from app.tools.ocr import(
    preprocess_image,
    extract_text,
    extract_fields,
    analyse_document
)
#test 1 image preprocessing 
def test_preprocessing():
    image = preprocess_image("data/synthetic/normal.png")
    assert image.ndim ==2
#test 2 invalid image path 
def test_invalid_image():
    with pytest.raises(ValueError):
        preprocess_image("missing.png")
#test 3 name extraction
def test_name_extraction():
    text = "Name: Alex Morgan"
    result = extract_fields(text)
    assert result["name"]=="Alex Morgan"
#test 4 id number rxtraction 
def test_id_extraction():
    text = "ID Number: TEST-123456"
    result = extract_fields(text)
    assert result["id_number"] == "TEST-123456"
#test 5 expiry date extraction 
def test_expiry_extraction():
    text = "Expiry Date: 12/05/2030"
    result = extract_fields(text)
    assert result["expiry_date"] == "12/05/2030"
#test 6 missing expiry date 
def test_missing_expiry():
    text = "Name: Alex Morgan"
    result = extract_fields(text)
    assert result["expiry_date"] is None
#test 7 blank image 
def test_blank_image():
    image = np.full((500, 800), 255, dtype=np.uint8)
    result = extract_text(image)
    assert result["text_detected"] is False
#test 8 complete ocr workflow 
def test_complete_ocr():
    result = analyse_document(
        "data/synthetic/normal.png"
    )
    assert result["text_detected"] is True
    assert result["average_confidence"]>0
    assert result["fields"]["name"]=="Alex Morgan"