# Student Data Analysis

Python project that analyses a student dataset (395 students, 31 columns): loads and cleans the data, finds averages and maximums, checks for missing values, generates graphs, and summarises the findings.

## Files
- `Student.csv` - raw dataset
- `cleaned_student.csv` - cleaned dataset
- `analysis.py` - analysis script (cleaning, statistics, graphs)
- `app.py` - Flask web entrypoint for Vercel
- `dashboard.py` - interactive front-end dashboard (Streamlit)
- `all_graphs.png` - all graphs combined in one image
- `age_distribution.png`, `absences_distribution.png`, `passrate_by_studytime.png`, `passrate_by_failures.png`, `passrate_by_absences.png`, `student_passed.png`, `correlation_heatmap.png` - generated graphs
- `requirements.txt` - dependencies

## Run
```bash
pip install -r requirements.txt

# 1. Analysis script (prints results, saves graphs)
python analysis.py

# 2. Interactive dashboard (opens in your browser)
streamlit run dashboard.py
```

The Flask app is deployed through `vercel.json`, which maps all requests to `app.py`.
It serves the generated charts from the repository and does not run the analysis
script during deployment.

## Dashboard Features
- Sidebar filters: school, sex, age range, wants higher education
- Summary cards: students, average age, average and maximum absences, pass rate
- Tabs: Overview charts, pass-rate factors, missing-data check, data table with CSV download

## Steps
1. Load the dataset
2. Clean the data (trim text, convert yes/no to 1/0, remove duplicates, check ranges)
3. Find averages and maximum values
4. Identify missing information
5. Generate graphs
6. Summarise findings

## Summary of Findings
- **Missing data:** none. All 395 rows are complete in all 31 columns.
- **Averages:** age 16.7 (max 22); absences 5.7 (median 4, max 75).
- **Overall pass rate:** 67.1%.
- **Past failures** are the strongest warning sign: pass rate falls from 75% (0 failures) to 48% (1) and about 18% (2).
- **Ambition matters:** students who want higher education pass at 69% vs 35% for those who don't.
- **Study time** helps modestly: over 5 hours a week gives about 75% pass rate vs about 65% for less.
- **High absences hurt:** pass rate drops to 57% at 11-20 absences and 47% at 21+. Students with zero absences pass at only 57%, which is worth investigating.
- Going out and age have mild negative links with passing.

Note: these are correlations and do not prove cause.
