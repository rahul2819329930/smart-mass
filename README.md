# Smart Mass

A small, lightweight BMI (Body Mass Index) calculator built with Flask and SQLite.

## Features

- Enter **age, height and weight** (metric: cm/kg, or imperial: ft-in/lb)
- Calculates **BMI** automatically
- Shows the **health category** (Underweight, Normal, Overweight, Obese) with a colour scale
- Gives **general health suggestions** for each category
- Shows your **healthy weight range** for your height
- Age-aware notes for **children/teens (under 18)** and **older adults (65+)**
- **BMI history** saved in SQLite. Each browser sees only its own history (no login needed)

## Tech stack

| Technology       | Purpose               |
| ---------------- | --------------------- |
| HTML, CSS        | Website design        |
| Python           | BMI calculation       |
| Flask            | Backend               |
| SQLite           | Store BMI records     |
| Git & GitHub     | Version control       |
| GitHub Actions   | Automated testing     |
| Vercel (Hobby)   | Hosting               |

## Project structure

```
app.py                 Flask routes (/, /calculate, /history/clear)
bmi.py                 BMI logic: formula, categories, healthy range, tips, validation
db.py                  SQLite helpers (create table, save, read, clear history)
templates/index.html   The page (form, result, history)
public/style.css       Styles
public/script.js       Switches between metric and imperial inputs
tests/test_bmi.py      Unit tests for bmi.py
.github/workflows/     GitHub Actions: runs the tests on every push and pull request
```

## How BMI is calculated

```
BMI = weight (kg) / height (m)²
```

| BMI           | Category    |
| ------------- | ----------- |
| below 18.5    | Underweight |
| 18.5 – 24.9   | Normal      |
| 25 – 29.9     | Overweight  |
| 30 and above  | Obese       |

Healthy weight range = 18.5 × height² to 24.9 × height² (height in metres).

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
flask --app app run --debug
```

Open http://127.0.0.1:5000. History is stored in `smart_mass.db` in the project folder.

## Run the tests

```powershell
pytest -v
```

## Deploy on Vercel

1. Push this repo to GitHub.
2. Go to [vercel.com/new](https://vercel.com/new), import the repository and click **Deploy**.
   No settings or environment variables are needed: Vercel detects the Flask `app` in `app.py`.
3. Every push to `main` redeploys automatically.

**Note about history on Vercel:** Vercel only allows writing files to `/tmp`, and that folder is
cleared when the server goes to sleep. So on the live site, history is temporary. Running locally,
history is kept permanently in `smart_mass.db`.

## Disclaimer

Smart Mass gives general information only and is not medical advice. BMI does not measure body fat
directly; talk to a doctor for a proper health check.
