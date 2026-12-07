"""BMI calculation logic for Smart Mass.

Everything here is plain Python with no Flask or database code,
so it is easy to read and easy to test.
"""

CM_PER_INCH = 2.54
KG_PER_LB = 0.45359237

# Allowed input ranges (after converting to metric).
AGE_MIN, AGE_MAX = 2, 120
HEIGHT_MIN_CM, HEIGHT_MAX_CM = 50, 250
WEIGHT_MIN_KG, WEIGHT_MAX_KG = 2, 350

# WHO adult BMI categories: (upper limit, name, colour key used by the CSS).
CATEGORIES = [
    (18.5, "Underweight", "blue"),
    (25.0, "Normal", "green"),
    (30.0, "Overweight", "orange"),
    (float("inf"), "Obese", "red"),
]

SUGGESTIONS = {
    "Underweight": [
        "Add healthy, energy-rich foods such as nuts, dairy, eggs and whole grains.",
        "Eat smaller meals more often if large meals feel hard.",
        "Try strength training 2-3 times a week to build muscle.",
        "Talk to a doctor if you are losing weight without trying.",
    ],
    "Normal": [
        "Keep a balanced diet with plenty of fruit, vegetables and protein.",
        "Aim for about 150 minutes of moderate activity each week.",
        "Sleep 7-9 hours a night and drink enough water.",
        "Check your BMI now and then to stay on track.",
    ],
    "Overweight": [
        "Cut back on sugary drinks, fried food and large portions.",
        "Walk more: a daily goal of 7,000-10,000 steps is a good start.",
        "Fill half your plate with vegetables at each meal.",
        "Aim for slow, steady weight loss of about 0.5 kg a week.",
    ],
    "Obese": [
        "Talk to a doctor about a safe weight-loss plan.",
        "Start with low-impact exercise such as walking, cycling or swimming.",
        "Choose high-fibre, high-protein meals to stay full longer.",
        "Avoid crash diets; small daily changes last longer.",
    ],
}


def to_metric(height, weight, units, height_in=0):
    """Convert height and weight to (cm, kg).

    Metric:   height is cm, weight is kg.
    Imperial: height is feet, height_in is inches, weight is pounds.
    """
    if units == "imperial":
        height_cm = (height * 12 + height_in) * CM_PER_INCH
        weight_kg = weight * KG_PER_LB
        return height_cm, weight_kg
    return height, weight


def calculate_bmi(weight_kg, height_cm):
    """BMI = weight (kg) / height (m) squared, rounded to 1 decimal."""
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)


def get_category(bmi):
    """Return (category name, colour key) for a BMI value."""
    for limit, name, colour in CATEGORIES:
        if bmi < limit:
            return name, colour
    return CATEGORIES[-1][1], CATEGORIES[-1][2]


def healthy_weight_range(height_cm):
    """Healthy weight range in kg for a height (BMI 18.5 to 24.9)."""
    height_m = height_cm / 100
    low = 18.5 * height_m ** 2
    high = 24.9 * height_m ** 2
    return round(low, 1), round(high, 1)


def kg_to_lb(kg):
    return round(kg / KG_PER_LB, 1)


def get_suggestions(category):
    return SUGGESTIONS.get(category, [])


def get_age_note(age):
    """Extra advice that depends on age (adult BMI ignores age)."""
    if age < 18:
        return ("For children and teens, BMI is compared with others of the same age "
                "and sex using BMI-for-age percentile charts. Treat this result as a rough "
                "guide and ask a doctor for a proper check.")
    if age >= 65:
        return ("For adults 65 and older, a BMI slightly above 25 is often fine. "
                "Staying active and keeping muscle strength matters more than the exact number.")
    return None


def _to_number(value, label, errors):
    try:
        return float(value)
    except (TypeError, ValueError):
        errors.append(f"Please enter a number for {label}.")
        return None


def validate(form):
    """Check the submitted form.

    Returns (data, errors). `data` holds age, height_cm, weight_kg and units
    when there are no errors.
    """
    errors = []
    units = form.get("units", "metric")
    if units not in ("metric", "imperial"):
        units = "metric"

    age = _to_number(form.get("age"), "age", errors)

    if units == "imperial":
        feet = _to_number(form.get("height_ft"), "height (feet)", errors)
        inches = _to_number(form.get("height_in") or 0, "height (inches)", errors)
        weight = _to_number(form.get("weight_lb"), "weight (lb)", errors)
        if inches is not None and not 0 <= inches < 12:
            errors.append("Inches must be between 0 and 11.")
        height = feet
    else:
        inches = 0
        height = _to_number(form.get("height_cm"), "height (cm)", errors)
        weight = _to_number(form.get("weight_kg"), "weight (kg)", errors)

    if errors:
        return None, errors

    if not AGE_MIN <= age <= AGE_MAX:
        errors.append(f"Age must be between {AGE_MIN} and {AGE_MAX}.")

    height_cm, weight_kg = to_metric(height, weight, units, inches)
    if not HEIGHT_MIN_CM <= height_cm <= HEIGHT_MAX_CM:
        errors.append("Height must be between 50 cm and 250 cm (about 1 ft 8 in to 8 ft 2 in).")
    if not WEIGHT_MIN_KG <= weight_kg <= WEIGHT_MAX_KG:
        errors.append("Weight must be between 2 kg and 350 kg (about 4 lb to 770 lb).")

    if errors:
        return None, errors

    data = {"age": int(age), "height_cm": height_cm, "weight_kg": weight_kg, "units": units}
    return data, []


def analyse(age, height_cm, weight_kg, units="metric"):
    """Build everything the results card needs."""
    bmi = calculate_bmi(weight_kg, height_cm)
    category, colour = get_category(bmi)
    low, high = healthy_weight_range(height_cm)
    if units == "imperial":
        weight_range = f"{kg_to_lb(low)} - {kg_to_lb(high)} lb"
    else:
        weight_range = f"{low} - {high} kg"

    # Position of the marker on the BMI scale bar (scale runs 15 to 40).
    marker = (min(max(bmi, 15), 40) - 15) / 25 * 100

    return {
        "bmi": bmi,
        "category": category,
        "colour": colour,
        "weight_range": weight_range,
        "suggestions": get_suggestions(category),
        "age_note": get_age_note(age),
        "marker": round(marker, 1),
    }
