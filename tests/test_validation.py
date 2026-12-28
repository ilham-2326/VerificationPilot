import pytest

from datetime import date

from app.tools.validation import (
    check_missing_fields,
    parse_date,
    check_expiry,
    check_dob,
    validate_fields
)
###CREATE USABLE SAMPLE DATA 
REVIEW_DATE = date(2026, 12, 28)

VALID_FIELDS = {
    "name": "Alex Morgan",
    "id_number": "TEST-123456",
    "date_of_birth": "12/05/2000",
    "expiry_date": "12/05/2030"
}
# TEST 1 - COMPLETE DOCUMENT 
def test_complete_document():

    result = validate_fields(
        VALID_FIELDS,
        REVIEW_DATE
    )

    assert result["next_step"] == "continue_checks"

#TEST 2 - MISSING NAME 
def test_missing_name():

    fields = VALID_FIELDS.copy() #we use copy here so that we create a sepersate dict and we do not modify the orignal dict

    fields["name"] = None

    result = check_missing_fields(fields)

    assert "name" in result 

#TEST 3: MISSING EXPIRY DATE 
def test_missing_expiry():

    fields = VALID_FIELDS.copy()

    fields["expiry_date"] = None

    result = validate_fields(fields, REVIEW_DATE)

    assert result["expiry_status"] == "unknown"

    assert result["next_step"] == "request_new_photo"

#TEST 4 : EXPIRED DOCUMENT 
def test_expired_document():

    result = check_expiry(
        "12/05/2020",
        REVIEW_DATE
    )

    assert result == "expired"

#TEST 5: VALID EXPIRY DATE 
def test_valid_expiry():

    result = check_expiry(
        "12/05/2030",
        REVIEW_DATE
    )

    assert result == "not_expired"

# TEST 6: INVALID CALENDER DATE 
def test_invalid_date():
    result = parse_date("31/02/2030")
    assert result is None 

#TEST7: FUTURE DATE OF BIRTH 
def test_future_dob():

    result = check_dob(
        "12/05/2050",
        REVIEW_DATE
    )

    assert result == "future_date"

#TEST 8: CONFLICTING DATES
def test_date_conflict():

    fields = VALID_FIELDS.copy()

    fields["expiry_date"] = "12/05/1995"

    result = validate_fields(fields, REVIEW_DATE)

    assert result["date_conflict"] is True

    assert result["next_step"] == "manual_review"

#TEST9" EMPTY DOCUMENT 
def test_empty_document(): 
    result = validate_fields({}, REVIEW_DATE)
    assert len(result["missing_fields"])==4
    assert result ["expiry_status"] == "unknown"
#parameterized testing

@pytest.mark.parametrize(
    "value, expected",
    [
        ("12/05/2030", date(2030, 5, 12)),
        ("31/02/2030", None),
        ("hello", None),
        ("2030-05-12", None),
        (None, None)
    ]
)
def test_date_formats(value, expected):

    assert parse_date(value) == expected