from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import logging

from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from app.agent.orchestrator import run_agent
from app.api.schemas import ReviewResponse


logger = logging.getLogger(__name__)


app = FastAPI(
    title="VerificationPilot API",
    description="AI-assisted document review system",
    version="1.0.0"
)


# Maximum upload size of 5 MB
MAX_FILE_SIZE = 5 * 1024 * 1024

# Maximum decoded image size
MAX_PIXELS = 20_000_000


ALLOWED_TYPES = {
    "image/png": "PNG",
    "image/jpeg": "JPEG"
}


@app.get("/")
def home():

    return {
        "message": "Welcome to VerificationPilot",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


@app.post("/review", response_model=ReviewResponse)
def review_document(file: UploadFile = File(...)):

    # Step 1 - Check the declared file type
    if file.content_type not in ALLOWED_TYPES:

        raise HTTPException(
            status_code=415,
            detail="Only PNG and JPEG images are supported."
        )

    # Step 2 - Read the uploaded image
    content = file.file.read(MAX_FILE_SIZE + 1)

    # Step 3 - Check for an empty file
    if not content:

        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    # Step 4 - Check file size
    if len(content) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 5 MB."
        )

    # Step 5 - Verify the actual image contents
    try:

        with Image.open(BytesIO(content)) as image:

            if image.format != ALLOWED_TYPES[file.content_type]:

                raise HTTPException(
                    status_code=415,
                    detail="Image format does not match file type."
                )

            if image.width * image.height > MAX_PIXELS:

                raise HTTPException(
                    status_code=413,
                    detail="Image resolution is too large."
                )

            image.load()

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted image."
        )

    # Step 6 - Select a safe temporary filename
    extension = (
        ".png"
        if file.content_type == "image/png"
        else ".jpg"
    )

    try:

        # Step 7 - Create temporary storage
        with TemporaryDirectory() as temp_dir:

            image_path = Path(temp_dir) / f"document{extension}"

            image_path.write_bytes(content)

            # Step 8 - Execute the existing AI agent
            result = run_agent(str(image_path))

            # Step 9 - Restore the original display name
            filename = Path(
                file.filename or "document"
            ).name

            result["filename"] = filename
            result["quality"]["filename"] = filename

            # Step 10 - Return the structured response
            return result

    except Exception:

        logger.exception("Document review failed")

        raise HTTPException(
            status_code=500,
            detail="Document analysis failed."
        )