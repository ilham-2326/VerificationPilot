# confirms your acc imge analysis functions
from pathlib import Path

import cv2
import numpy as np

# THRESHOLDS
BLUR_THRESHOLD = 100.0
MIN_BRIGHTNESS = 60.0
MAX_BRIGHTNESS = 220.0
MAX_GLARE_PERCENTAGE = 5.0


# Creating a Blur function
def check_blur(gray: np.ndarray) -> float:
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    score = laplacian.var()  # laplacian is a filter
    return float(score)


# Implement brightness detection
def check_brightness(gray: np.ndarray) -> float:
    brightness = np.mean(gray)
    return float(brightness)


# implement glare detection
def detect_glare(gray: np.ndarray) -> float:
    bright_pixcels = np.count_nonzero(gray >= 250)
    total_pixels = gray.size
    glare_percentage = (bright_pixcels / total_pixels) * 100

    return float(glare_percentage)


# implement resolution check
def check_resolution(image: np.ndarray) -> dict:

    height, width = image.shape[:2]

    return {
        "width": width,
        "height": height,
        "valid": max(width, height) >= 800 and min(width, height) >= 500,
    }


# creating analyse_image()
def analyse_image(image_path: str) -> dict:
    # load image
    image = cv2.imread(str(image_path))
    # handle invalid output
    if image is None:
        raise ValueError(f"Unable to read image{image_path}")
    # convert to greyscale once
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # run all quality checks
    blurscore = check_blur(gray)
    brightness = check_brightness(gray)
    glare = detect_glare(gray)
    resolution = check_resolution(gray)
    # Store detected problems
    # Store detected problems
    issues = []

    if blurscore < BLUR_THRESHOLD:
        issues.append("blurry")

    if brightness < MIN_BRIGHTNESS:
        issues.append("too_dark")

    elif brightness > MAX_BRIGHTNESS:
        issues.append("too_bright")

    if glare > MAX_GLARE_PERCENTAGE:
        issues.append("possible_glare")

    if not resolution["valid"]:
        issues.append("low_resolution")

    # Return structured output
    return {
        "filename": Path(image_path).name,
        "blur_score": round(blurscore, 2),
        "brightness": round(brightness, 2),
        "glare_percentage": round(glare, 2),
        "width": resolution["width"],
        "height": resolution["height"],
        "issues": issues,
        "passed": len(issues) == 0,
    }


if __name__ == "__main__":
    import json

    folder = Path("data/synthetic")

    for image_path in sorted(folder.glob("*.png")):
        result = analyse_image(str(image_path))

        print(json.dumps(result, indent=4))
