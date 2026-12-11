"""Student Data Analysis - interactive dashboard (Streamlit).
Run with:  streamlit run dashboard.py
"""
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Student Data Analysis", page_icon="🎓", layout="wide")

C, R = "#3b6ea5", "#c8553d"
STUDY_LABELS = {1: "<2h", 2: "2-5h", 3: "5-10h", 4: ">10h"}


@st.cache_data
def load_data():
    raw = pd.read_csv("Student.csv")
    clean = pd.read_csv("cleaned_student.csv")
    return raw, clean


raw, df = load_data()

st.title("🎓 Student Data Analysis Dashboard")
st.caption("Explore student performance. Use the filters on the left to slice the data.")

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
schools = st.sidebar.multiselect("School", sorted(df.school.unique()), default=sorted(df.school.unique()))
sexes = st.sidebar.multiselect("Sex", sorted(df.sex.unique()), default=sorted(df.sex.unique()))
age_min, age_max = int(df.age.min()), int(df.age.max())
ages = st.sidebar.slider("Age range", age_min, age_max, (age_min, age_max))
higher = st.sidebar.radio("Wants higher education", ["All", "Yes", "No"], horizontal=True)

f = df[df.school.isin(schools) & df.sex.isin(sexes) & df.age.between(*ages)]
if higher != "All":
    f = f[f.higher == (1 if higher == "Yes" else 0)]

if f.empty:
    st.warning("No students match these filters. Try widening them.")
    st.stop()

# ---------------- KPI row ----------------
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Students", len(f))
c2.metric("Average age", f"{f.age.mean():.1f}")
c3.metric("Average absences", f"{f.absences.mean():.1f}")
c4.metric("Max absences", int(f.absences.max()))
c5.metric("Pass rate", f"{f.passed.mean() * 100:.1f}%")

tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🎯 Pass-rate factors", "❓ Missing data", "📄 Data"])

# ---------------- Overview ----------------
with tab1:
    a, b = st.columns(2)
    with a:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.hist(f.age, bins=range(int(f.age.min()), int(f.age.max()) + 2), color=C, edgecolor="white", align="left")
        ax.set(title="Age distribution", xlabel="Age", ylabel="Students")
        ax.spines[["top", "right"]].set_visible(False)
        st.pyplot(fig)
    with b:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.hist(f.absences, bins=25, color=C, edgecolor="white")
        ax.axvline(f.absences.mean(), color=R, ls="--", label=f"Mean = {f.absences.mean():.1f}")
        ax.set(title="Absences distribution", xlabel="Days absent", ylabel="Students")
        ax.legend(frameon=False)
        ax.spines[["top", "right"]].set_visible(False)
        st.pyplot(fig)

    a, b = st.columns(2)
    with a:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.pie([int(f.passed.sum()), int((1 - f.passed).sum())], labels=["Passed", "Not passed"],
               autopct="%1.0f%%", colors=[C, R], startangle=90, wedgeprops={"edgecolor": "white"})
        ax.set_title("Overall outcome")
        st.pyplot(fig)
    with b:
        st.subheader("Averages and maximums")
        num = ["age", "studytime", "failures", "goout", "walc", "health", "absences"]
        st.dataframe(f[num].agg(["mean", "median", "max"]).T.round(2), width="stretch")

# ---------------- Pass-rate factors ----------------
with tab2:
    def bar(series, title, xlabel, color=C):
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar([str(i) for i in series.index], series.values, color=color)
        for i, v in enumerate(series.values):
            ax.text(i, v + 1, f"{v:.0f}%", ha="center")
        ax.set(title=title, xlabel=xlabel, ylabel="% passed", ylim=(0, 100))
        ax.spines[["top", "right"]].set_visible(False)
        st.pyplot(fig)

    a, b = st.columns(2)
    with a:
        s = f.groupby("studytime").passed.mean() * 100
        s.index = [STUDY_LABELS[i] for i in s.index]
        bar(s, "Pass rate by weekly study time", "Study time")
    with b:
        bar(f.groupby("failures").passed.mean() * 100, "Pass rate by past failures", "Past failures", R)

    a, b = st.columns(2)
    with a:
        grp = pd.cut(f.absences, [-1, 0, 5, 10, 20, 100], labels=["0", "1-5", "6-10", "11-20", "21+"])
        bar(f.groupby(grp, observed=True).passed.mean() * 100, "Pass rate by absences", "Days absent")
    with b:
        h = f.groupby("higher").passed.mean() * 100
        h.index = ["No" if i == 0 else "Yes" for i in h.index]
        bar(h, "Pass rate by wanting higher education", "Wants higher education")

    st.subheader("Correlation with passing")
    num = ["age", "medu", "fedu", "traveltime", "studytime", "failures", "famrel",
           "freetime", "goout", "dalc", "walc", "health", "absences"]
    corr = f[num + ["passed"]].corr()["passed"].drop("passed").sort_values()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(corr.index, corr.values, color=[R if v < 0 else C for v in corr.values])
    ax.set(xlabel="Correlation with passed")
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig)
    st.caption("Correlation does not prove cause.")

# ---------------- Missing data ----------------
with tab3:
    miss = raw.isna().sum()
    st.metric("Total missing values in the raw dataset", int(miss.sum()))
    if miss.sum() == 0:
        st.success("No missing values. All columns are complete.")
    else:
        st.dataframe(miss[miss > 0].rename("Missing"), width="stretch")
    st.dataframe(pd.DataFrame({"Missing": miss, "Data type": raw.dtypes.astype(str)}), width="stretch")

# ---------------- Data ----------------
with tab4:
    st.write(f"Showing {len(f)} of {len(df)} students")
    st.dataframe(f, width="stretch")
    st.download_button("Download filtered data (CSV)", f.to_csv(index=False), "filtered_students.csv", "text/csv")
