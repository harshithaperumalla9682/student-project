"""Vercel-compatible web entrypoint for the student data dashboard."""
from pathlib import Path

import pandas as pd
from flask import Flask, send_from_directory


BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
CHART_FILES = {
    "age_distribution.png",
    "absences_distribution.png",
    "passrate_by_studytime.png",
    "passrate_by_failures.png",
    "passrate_by_absences.png",
    "student_passed.png",
    "correlation_heatmap.png",
}


@app.get("/")
def dashboard():
    df = pd.read_csv(BASE_DIR / "cleaned_student.csv")
    pass_rate = df["passed"].mean() * 100
    missing = int(df.isna().sum().sum())

    charts = [
        ("Age distribution", "age_distribution.png"),
        ("Absences distribution", "absences_distribution.png"),
        ("Pass rate by study time", "passrate_by_studytime.png"),
        ("Pass rate by past failures", "passrate_by_failures.png"),
        ("Pass rate by absences", "passrate_by_absences.png"),
        ("Overall outcome", "student_passed.png"),
        ("Correlation heatmap", "correlation_heatmap.png"),
    ]
    chart_html = "".join(
        f'<article><h2>{title}</h2><img src="/charts/{filename}" alt="{title}"></article>'
        for title, filename in charts
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Student Data Analysis</title>
  <style>
    body {{ margin: 0; font-family: Arial, sans-serif; background: #f4f7fb; color: #172b4d; }}
    main {{ max-width: 1200px; margin: auto; padding: 2rem 1rem; }}
    h1 {{ margin-bottom: .25rem; }}
    .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin: 2rem 0; }}
    .metric, article {{ background: white; border-radius: 12px; box-shadow: 0 2px 10px #d8e0ea; }}
    .metric {{ padding: 1.25rem; }}
    .metric strong {{ display: block; font-size: 1.75rem; margin-top: .35rem; }}
    .charts {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 1.25rem; }}
    article {{ padding: 1rem; }}
    article h2 {{ font-size: 1.1rem; }}
    img {{ display: block; width: 100%; height: auto; }}
  </style>
</head>
<body>
  <main>
    <h1>Student Data Analysis</h1>
    <p>Overview of student performance and factors associated with passing.</p>
    <section class="metrics">
      <div class="metric">Students<strong>{len(df)}</strong></div>
      <div class="metric">Pass rate<strong>{pass_rate:.1f}%</strong></div>
      <div class="metric">Missing values<strong>{missing}</strong></div>
      <div class="metric">Average absences<strong>{df["absences"].mean():.1f}</strong></div>
    </section>
    <section class="charts">{chart_html}</section>
  </main>
</body>
</html>"""


@app.get("/charts/<path:filename>")
def chart(filename):
    if filename not in CHART_FILES:
        return "Chart not found", 404
    return send_from_directory(BASE_DIR, filename)
