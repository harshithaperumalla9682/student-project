"""Student data analysis: load, clean, summarise, find missing values, plot."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PATH = "Student.csv"
OUT = ""

# 1. LOAD ---------------------------------------------------------------
df = pd.read_csv(PATH)
print("Shape:", df.shape)

# 2. CLEAN --------------------------------------------------------------
raw_rows = len(df)
df.columns = df.columns.str.strip().str.lower()
for c in df.select_dtypes(include=["object", "string"]).columns:
    df[c] = df[c].astype(str).str.strip().str.lower().replace({"nan": pd.NA, "": pd.NA})
dups = df.duplicated().sum()
df = df.drop_duplicates()
yn = ["schoolsup","famsup","paid","activities","nursery","higher","internet","romantic","passed"]
for c in yn:
    df[c] = df[c].map({"yes": 1, "no": 0}).astype("Int64")
print(f"Duplicates removed: {dups}; rows {raw_rows} -> {len(df)}")

# range checks on 1-5 style rating columns and age
rating_cols = ["medu","fedu","famrel","freetime","goout","dalc","walc","health"]
bad = {c: int((~df[c].between(0, 5)).sum()) for c in rating_cols}
print("Out-of-range rating values:", bad)
print("Age range:", df.age.min(), "-", df.age.max())

# 3. MISSING INFORMATION -------------------------------------------------
missing = df.isna().sum()
print("\nMissing values per column (total):", int(missing.sum()))
print(missing[missing > 0] if missing.sum() else "None - no missing values in any column")

# 4. AVERAGES & MAXIMUMS -------------------------------------------------
num = ["age","medu","fedu","traveltime","studytime","failures","famrel",
       "freetime","goout","dalc","walc","health","absences"]
stats = df[num].agg(["mean","median","max","min"]).T.round(2)
print("\n", stats)
print("\nPass rate: %.1f%%" % (df.passed.mean()*100))
print("\nAverage absences by sex:\n", df.groupby("sex").absences.mean().round(2))
print("\nAverage absences by school:\n", df.groupby("school").absences.mean().round(2))
print("\nPass rate by studytime:\n", (df.groupby("studytime").passed.mean()*100).round(1))
print("\nPass rate by failures:\n", (df.groupby("failures").passed.mean()*100).round(1))
print("\nPass rate by higher-ed ambition:\n", (df.groupby("higher").passed.mean()*100).round(1))
print("\nPass rate by absences group:")
bins = pd.cut(df.absences, [-1,0,5,10,20,100], labels=["0","1-5","6-10","11-20","21+"])
print((df.groupby(bins, observed=True).passed.mean()*100).round(1))
print("\nTop 5 absences:\n", df.nlargest(5, "absences")[["school","sex","age","absences","passed"]])
print("\nCorrelation with passed:\n", df[num+["passed"]].corr()["passed"].drop("passed").round(3).sort_values())

# 5. GRAPHS --------------------------------------------------------------
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})
C = "#3b6ea5"; R = "#c8553d"

fig, ax = plt.subplots(figsize=(6,4))
ax.hist(df.age, bins=range(df.age.min(), df.age.max()+2), color=C, edgecolor="white", align="left")
ax.set(title="Age distribution", xlabel="Age", ylabel="Students"); fig.tight_layout()
fig.savefig(OUT+"age_distribution.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(6,4))
ax.hist(df.absences, bins=25, color=C, edgecolor="white")
ax.axvline(df.absences.mean(), color=R, ls="--", label=f"Mean = {df.absences.mean():.1f}")
ax.set(title="Absences distribution", xlabel="Days absent", ylabel="Students"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(OUT+"absences_distribution.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(6,4))
p = df.groupby("studytime").passed.mean()*100
ax.bar(["<2h","2-5h","5-10h",">10h"], p.values, color=C)
for i, v in enumerate(p.values): ax.text(i, v+1, f"{v:.0f}%", ha="center")
ax.set(title="Pass rate by weekly study time", ylabel="% passed", ylim=(0,100)); fig.tight_layout()
fig.savefig(OUT+"passrate_by_studytime.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(6,4))
p = df.groupby("failures").passed.mean()*100
ax.bar(p.index.astype(str), p.values, color=R)
for i, v in enumerate(p.values): ax.text(i, v+1, f"{v:.0f}%", ha="center")
ax.set(title="Pass rate by past class failures", xlabel="Past failures", ylabel="% passed", ylim=(0,100))
fig.tight_layout(); fig.savefig(OUT+"passrate_by_failures.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(6,4))
g = df.groupby("absences").agg(n=("passed","size"), r=("passed","mean"))
p = (df.groupby(bins, observed=True).passed.mean()*100)
ax.bar(p.index.astype(str), p.values, color=C)
for i, v in enumerate(p.values): ax.text(i, v+1, f"{v:.0f}%", ha="center")
ax.set(title="Pass rate by number of absences", xlabel="Days absent", ylabel="% passed", ylim=(0,100))
fig.tight_layout(); fig.savefig(OUT+"passrate_by_absences.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(6,4))
lab = ["Passed","Not passed"]; cnt = [int(df.passed.sum()), int((1-df.passed).sum())]
ax.pie(cnt, labels=lab, autopct="%1.0f%%", colors=[C, R], startangle=90, wedgeprops={"edgecolor":"white"})
ax.set_title("Overall outcome"); fig.tight_layout(); fig.savefig(OUT+"student_passed.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(7,5))
corr = df[num+["passed"]].corr()
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr))); ax.set_xticklabels(corr.columns, rotation=60, ha="right")
ax.set_yticks(range(len(corr))); ax.set_yticklabels(corr.columns)
fig.colorbar(im, shrink=.8); ax.set_title("Correlation heatmap"); fig.tight_layout()
fig.savefig(OUT+"correlation_heatmap.png"); plt.close(fig)


# 6. ALL GRAPHS IN ONE IMAGE ---------------------------------------------
fig, axs = plt.subplots(2, 4, figsize=(22, 10))
axs = axs.ravel()

axs[0].hist(df.age, bins=range(df.age.min(), df.age.max()+2), color=C, edgecolor="white", align="left")
axs[0].set(title="Age distribution", xlabel="Age", ylabel="Students")

axs[1].hist(df.absences, bins=25, color=C, edgecolor="white")
axs[1].axvline(df.absences.mean(), color=R, ls="--", label=f"Mean = {df.absences.mean():.1f}")
axs[1].set(title="Absences distribution", xlabel="Days absent", ylabel="Students"); axs[1].legend(frameon=False)

p = df.groupby("studytime").passed.mean()*100
axs[2].bar(["<2h","2-5h","5-10h",">10h"], p.values, color=C)
for i, v in enumerate(p.values): axs[2].text(i, v+1, f"{v:.0f}%", ha="center")
axs[2].set(title="Pass rate by weekly study time", ylabel="% passed", ylim=(0,100))

p = df.groupby("failures").passed.mean()*100
axs[3].bar(p.index.astype(str), p.values, color=R)
for i, v in enumerate(p.values): axs[3].text(i, v+1, f"{v:.0f}%", ha="center")
axs[3].set(title="Pass rate by past failures", xlabel="Past failures", ylabel="% passed", ylim=(0,100))

p = df.groupby(bins, observed=True).passed.mean()*100
axs[4].bar(p.index.astype(str), p.values, color=C)
for i, v in enumerate(p.values): axs[4].text(i, v+1, f"{v:.0f}%", ha="center")
axs[4].set(title="Pass rate by absences", xlabel="Days absent", ylabel="% passed", ylim=(0,100))

axs[5].pie([int(df.passed.sum()), int((1-df.passed).sum())], labels=["Passed","Not passed"],
           autopct="%1.0f%%", colors=[C, R], startangle=90, wedgeprops={"edgecolor":"white"})
axs[5].set_title("Overall outcome")

corr = df[num+["passed"]].corr()
im = axs[6].imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
axs[6].set_xticks(range(len(corr))); axs[6].set_xticklabels(corr.columns, rotation=60, ha="right", fontsize=7)
axs[6].set_yticks(range(len(corr))); axs[6].set_yticklabels(corr.columns, fontsize=7)
axs[6].set_title("Correlation heatmap")

axs[7].axis("off")
axs[7].text(0, 0.95, "Key facts", fontsize=15, weight="bold", va="top")
axs[7].text(0, 0.82,
    f"Students: {len(df)}\n"
    f"Missing values: {int(df.isna().sum().sum())}\n"
    f"Average age: {df.age.mean():.1f} (max {df.age.max()})\n"
    f"Average absences: {df.absences.mean():.1f} (max {df.absences.max()})\n"
    f"Pass rate: {df.passed.mean()*100:.1f}%",
    fontsize=13, va="top", linespacing=1.9)

fig.suptitle("Student Data Analysis - All Graphs", fontsize=20, weight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig(OUT+"all_graphs.png"); plt.close(fig)

df.to_csv("cleaned_student.csv", index=False)
print("\nSaved charts and cleaned CSV.")
