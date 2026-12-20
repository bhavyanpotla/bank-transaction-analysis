"""Build a static copy of the dashboard in ./site for Netlify.
Run after prepare.py:  py export_static.py"""
import os, shutil
from app import app

c = app.test_client()
os.makedirs("site/download", exist_ok=True)
html = c.get("/").get_data(as_text=True)
for i in range(5):
    open(f"site/download/query_{i+1}.csv", "wb").write(c.get(f"/download/query/{i}").data)
    html = html.replace(f"/download/query/{i}", f"/download/query_{i+1}.csv")
open("site/download/cleaned_transactions.csv", "wb").write(c.get("/download/data").data)
html = html.replace("/download/data", "/download/cleaned_transactions.csv")
open("site/index.html", "w", encoding="utf-8").write(html)
shutil.copytree("static", "site/static", dirs_exist_ok=True)
print("Done. Upload the 'site' folder to Netlify.")
