"""Clean the Kaggle data, save it to SQLite and draw the charts.
Run: python prepare.py fraudTrain.csv"""
import sys, sqlite3, hashlib
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns

df = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "fraudTrain.csv")
report = {"Raw rows": len(df)}
df = df[["trans_num","trans_date_trans_time","cc_num","merchant","category","amt",
         "gender","city","state","dob","is_fraud"]]
report["Missing values"] = int(df.isna().sum().sum())
report["Duplicate transactions"] = int(df.duplicated("trans_num").sum())
df = df.drop_duplicates("trans_num").copy()

# consistent formats
df["date"] = pd.to_datetime(df.trans_date_trans_time, errors="coerce")
df["dob"] = pd.to_datetime(df.dob, errors="coerce")
df["amt"] = pd.to_numeric(df.amt, errors="coerce")
df = df.dropna(subset=["date","dob","amt","category"])
df = df[df.amt > 0]
df["merchant"] = df.merchant.str.replace("fraud_", "", regex=False).str.strip()
df["category"] = df.category.str.replace("_", " ").str.strip().str.title()
df["gender"] = df.gender.str.strip().str.upper()
df["city"] = df.city.str.strip().str.title()
df = df.sample(min(50000, len(df)), random_state=42)

# outliers are flagged, not deleted
q1, q3 = df.amt.quantile([.25, .75])
df["is_outlier"] = (df.amt > q3 + 1.5*(q3-q1)).astype(int)
report["Rows used"] = len(df)
report["High-value outliers flagged"] = int(df.is_outlier.sum())

# features and encoding
df["month"] = df.date.dt.strftime("%Y-%m")
df["hour"] = df.date.dt.hour
age = (df.date - df.dob).dt.days // 365
df["age_group"] = pd.cut(age, [0,25,35,45,55,65,200],
    labels=["25 or under","26-35","36-45","46-55","56-65","Over 65"]).astype(str)
df["gender_code"] = df.gender.map({"F":0,"M":1})
df["category_code"] = df.category.astype("category").cat.codes
df["customer_id"] = df.cc_num.astype(str).map(lambda x: hashlib.sha256(x.encode()).hexdigest()[:10])
df = df.drop(columns=["cc_num","dob","trans_date_trans_time"])
df["date"] = df.date.astype(str)

with sqlite3.connect("bank.db") as con:
    df.to_sql("transactions", con, if_exists="replace", index=False)
    pd.DataFrame({"step": list(report), "value": list(report.values())}).to_sql(
        "cleaning_report", con, if_exists="replace", index=False)

sns.set_theme(style="whitegrid")
def save(name):
    plt.tight_layout(); plt.savefig(f"static/{name}.png", dpi=120); plt.close()

plt.figure(figsize=(8,5))
s = df.groupby("category").amt.sum().sort_values(ascending=False)
sns.barplot(x=s.values, y=s.index, color="#146c60"); plt.title("Total spend by category (USD)"); plt.ylabel(""); save("category")
plt.figure(figsize=(8,5))
df.groupby("month").amt.sum().plot(marker="o", color="#146c60"); plt.title("Monthly spend (USD)"); plt.xlabel(""); save("monthly")
plt.figure(figsize=(8,5))
sns.histplot(df.amt, bins=50, log_scale=True, color="#146c60"); plt.title("Transaction amounts (log scale)"); plt.xlabel("USD"); save("amounts")
plt.figure(figsize=(9,6))
sns.heatmap(df.pivot_table(index="category", columns="age_group", values="amt", aggfunc="sum")/1000,
            cmap="YlGnBu", annot=True, fmt=".0f"); plt.title("Spend by category and age (USD thousands)"); plt.xlabel(""); plt.ylabel(""); save("age")
print(report)
