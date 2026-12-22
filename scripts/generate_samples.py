#Creates Fake document images for test 
from pathlib import Path

import cv2
import numpy as np


OUTPUT_DIR = Path("data/synthetic")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def generate_samples():

    # Create a light grey image
    image = np.full((650, 1000, 3), 200, dtype=np.uint8)

    # Draw a document border
    cv2.rectangle(
        image, (20, 20), (980, 630), (30, 30, 30), 3
    )

    # Add synthetic document information
    fields = [
        "SAMPLE ID - FOR TESTING ONLY",
        "Name: Alex Morgan",
        "ID Number: TEST-123456",
        "Date of Birth: 12/05/2000",
        "Expiry Date: 12/05/2030",
    ]

    for index, field in enumerate(fields):
        cv2.putText(
            image,
            field,
            (60, 100 + index * 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.2,
            (20, 20, 20),
            3,
        )

    # 1. Normal image
    cv2.imwrite(str(OUTPUT_DIR / "normal.png"), image)

    # 2. Blurry image
    blurry = cv2.GaussianBlur(image, (31, 31), 0)
    cv2.imwrite(str(OUTPUT_DIR / "blurry.png"), blurry)

    # 3. Dark image
    dark = cv2.convertScaleAbs(image, alpha=0.25)
    cv2.imwrite(str(OUTPUT_DIR / "dark.png"), dark)

    # 4. Overexposed image
    bright = cv2.convertScaleAbs(image, alpha=1.3)
    cv2.imwrite(str(OUTPUT_DIR / "bright.png"), bright)

    # 5. Simulated glare
    glare = image.copy()

    cv2.circle(
        glare, (500, 300), 140, (255, 255, 255), -1
    )

    cv2.imwrite(str(OUTPUT_DIR / "glare.png"), glare)

    # 6. Low-resolution image
    small = cv2.resize(image, (300, 195))

    cv2.imwrite(
        str(OUTPUT_DIR / "low_resolution.png"), small
    )

    print("Synthetic images generated successfully.")


if __name__ == "__main__":
    generate_samples()