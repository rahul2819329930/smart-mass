"""Unit tests for the BMI logic in bmi.py."""

import os
import sys

import pytest

# Make bmi.py importable when running `pytest` from the project folder.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bmi  # noqa: E402


def test_calculate_bmi():
    assert bmi.calculate_bmi(70, 175) == 22.9
    assert bmi.calculate_bmi(50, 160) == 19.5


@pytest.mark.parametrize(
    "value, expected",
    [
        (15.0, "Underweight"),
        (18.4, "Underweight"),
        (18.5, "Normal"),
        (24.9, "Normal"),
        (25.0, "Overweight"),
        (29.9, "Overweight"),
        (30.0, "Obese"),
        (45.0, "Obese"),
    ],
)
def test_category_boundaries(value, expected):
    assert bmi.get_category(value)[0] == expected


def test_healthy_weight_range():
    assert bmi.healthy_weight_range(175) == (56.7, 76.3)


def test_imperial_conversion():
    height_cm, weight_kg = bmi.to_metric(5, 154, "imperial", height_in=9)
    assert height_cm == pytest.approx(175.26)
    assert weight_kg == pytest.approx(69.85, abs=0.01)
    assert bmi.calculate_bmi(weight_kg, height_cm) == 22.7


def test_metric_is_unchanged():
    assert bmi.to_metric(170, 65, "metric") == (170, 65)


def test_age_notes():
    assert "BMI-for-age" in bmi.get_age_note(15)
    assert bmi.get_age_note(30) is None
    assert "65" in bmi.get_age_note(70)


def test_suggestions_for_every_category():
    for _, name, _ in bmi.CATEGORIES:
        assert len(bmi.get_suggestions(name)) >= 3


def test_validate_good_metric_input():
    data, errors = bmi.validate({"units": "metric", "age": "25", "height_cm": "175", "weight_kg": "70"})
    assert errors == []
    assert data == {"age": 25, "height_cm": 175.0, "weight_kg": 70.0, "units": "metric"}


def test_validate_good_imperial_input():
    form = {"units": "imperial", "age": "40", "height_ft": "5", "height_in": "9", "weight_lb": "154"}
    data, errors = bmi.validate(form)
    assert errors == []
    assert data["height_cm"] == pytest.approx(175.26)


@pytest.mark.parametrize(
    "form",
    [
        {"units": "metric", "age": "abc", "height_cm": "175", "weight_kg": "70"},
        {"units": "metric", "age": "1", "height_cm": "175", "weight_kg": "70"},
        {"units": "metric", "age": "25", "height_cm": "20", "weight_kg": "70"},
        {"units": "metric", "age": "25", "height_cm": "175", "weight_kg": "999"},
        {"units": "metric", "age": "25", "height_cm": "", "weight_kg": "70"},
        {"units": "imperial", "age": "25", "height_ft": "5", "height_in": "14", "weight_lb": "150"},
    ],
)
def test_validate_bad_input(form):
    data, errors = bmi.validate(form)
    assert data is None
    assert errors


def test_analyse_imperial_shows_pounds():
    result = bmi.analyse(30, 175, 70, units="imperial")
    assert result["category"] == "Normal"
    assert result["weight_range"].endswith("lb")
    assert 0 <= result["marker"] <= 100
