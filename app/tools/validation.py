from datetime import datetime, date 
from pathlib import Path 
import json 
import re 

from app.tools.ocr import analyse_document
##requireed feilds 

REQUIRED_FIELDS= [
    "name",
    "id_number",
    "date_of_birth",
    "expiry_date"
]
###

#checks for missing feilds 
def check_missing_fields(fields: dict)-> list: 
    missing_fields = [] #STORES THE NAME FOR MISSING FEILDS 
    for field in REQUIRED_FIELDS:#CHECKS ALL FOUR FEILDS INDIVIDUALLY 
        value = fields.get(field)
        if value is None or not value.strip():
            missing_fields.append(field)
    return missing_fields

#convert extracted text into a date 
def parse_date(value: str | None) -> date | None:

    if not value:
        return None

    value = value.strip()

    if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", value):
        return None

    try:

        parsed_date = datetime.strptime(
            value,
            "%d/%m/%Y"
        ).date()

        return parsed_date
    except ValueError : 
        return None
#check whether the document has expired or not 
def check_expiry(expiry_date: str|None,review_date: date)-> str:
    expiry = parse_date(expiry_date)
    if expiry is None: 
        return "unknown"
    if expiry < review_date:
        return "expired"
    return "not_expired"

#Validate date of birth validation 
def check_dob(
    dob: str | None,
    review_date: date
) -> str:

    if dob is None or not dob.strip():
        return "missing"

    birth_date = parse_date(dob)

    if birth_date is None:
        return "invalid"

    if birth_date > review_date:
        return "future_date"

    return "valid"
#Build the decision engine 
#detemine the next action 
def make_decision(
        missing_fields: list,
        expiry_status: str,
        dob_status: str,
        date_conflict: bool
)-> str:
    if date_conflict: 
        return "manual_review"
    if dob_status in ["invalid", "future_date"]:
        return "manual_review"
    if(
        expiry_status=="unknown" and "expiry_date" not in missing_fields
    ):
        return "manual_review"
    if  missing_fields:
        return "request_new_photo"
    if expiry_status == "expired":
        return "request_current_document"

    return "continue_checks"

#### COMPLETE DOCUMENT VALIDATION TOOL 
def validate_fields(
        fields: dict,
        review_date: date |None = None 
)-> dict:
    if review_date is None: 
        review_date = date.today()
    missing_fields = check_missing_fields(fields)

    expiry_status = check_expiry(fields.get("expiry_date"), review_date)

    dob_status = check_dob(fields.get("date_of_birth"), review_date)

    expiry = parse_date(fields.get("expiry_date"))
    birth = parse_date(fields.get("date_of_birth"))

    date_conflict = False
    if birth is not None and expiry is not None:

        if expiry < birth:
            date_conflict = True
            expiry_status = "unknown"

    decision = make_decision(
        missing_fields,
        expiry_status,
        dob_status,
        date_conflict
    )

    return {
        "missing_fields": missing_fields,
        "expiry_status": expiry_status,
        "dob_status": dob_status,
        "date_conflict": date_conflict,
        "next_step": decision
    } 
# Run validation on synthetic documents

if __name__ == "__main__":

    folder = Path("data/synthetic")

    for image_path in sorted(folder.glob("*.png")):

        ocr_result = analyse_document(
            str(image_path)
        )

        fields = ocr_result["fields"]

        validation_result = validate_fields(
            fields
        )

        result = {
            "filename": image_path.name,
            "fields": fields,
            "validation": validation_result
        }

        print(json.dumps(result, indent=4))