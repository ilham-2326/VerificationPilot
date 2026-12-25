# Automatically checks wheather your functions work import pytest
import pytest

from app.tools.image_quality import analyse_image


def test_normal_image():

    result = analyse_image("data/synthetic/normal.png")

    assert result["passed"] is True
    assert result["issues"] == []


def test_blurry_image():

    result = analyse_image("data/synthetic/blurry.png")

    assert "blurry" in result["issues"]
    assert result["passed"] is False


def test_dark_image():

    result = analyse_image("data/synthetic/dark.png")

    assert "too_dark" in result["issues"]


def test_bright_image():

    result = analyse_image("data/synthetic/bright.png")

    assert "too_bright" in result["issues"]


def test_glare_image():

    result = analyse_image("data/synthetic/glare.png")

    assert "possible_glare" in result["issues"]


def test_low_resolution():

    result = analyse_image("data/synthetic/low_resolution.png")

    assert "low_resolution" in result["issues"]


def test_invalid_image():

    with pytest.raises(ValueError):
        analyse_image("data/synthetic/missing.png")
