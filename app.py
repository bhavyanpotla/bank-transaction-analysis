import sqlite3, csv, io, zipfile, glob
from flask import Flask, render_template, jsonify, Response, abort, Response, abort

app = Flask(__name__)

def run(sql):
    con = sqlite3.connect("bank.db")
    con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute(sql)]
    con.close()
    return rows

def queries():
    out = []
    for block in open("queries.sql").read().split("-- ")[1:]:
        title, sql = block.split("\n", 1)
        out.append({"title": title, "sql": sql.strip(), "rows": run(sql)})
    return out

@app.route("/")
def home():
    kpi = run("SELECT COUNT(*) n, SUM(amt) total, AVG(amt) average, COUNT(DISTINCT customer_id) customers FROM transactions")[0]
    q = queries()
    top = q[0]["rows"][0]
    peak = max(q[2]["rows"], key=lambda r: r["total"])
    return render_template("index.html", kpi=kpi, queries=q, top=top, peak=peak,
                           report=run("SELECT * FROM cleaning_report"))

@app.route("/api/results")
def api():
    return jsonify(queries())

def to_csv(rows):
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
    return s.getvalue()

@app.route("/download/<int:i>.csv")
def download_csv(i):
    q = queries()
    if i >= len(q):
        abort(404)
    return Response(to_csv(q[i]["rows"]), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=result_{i+1}.csv"})

@app.route("/download/all.zip")
def download_all():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for i, q in enumerate(queries(), 1):
            z.writestr(f"result_{i}.csv", to_csv(q["rows"]))
        for f in glob.glob("static/*.png"):
            z.write(f)
    return Response(b.getvalue(), mimetype="application/zip",
                    headers={"Content-Disposition": "attachment; filename=results.zip"})

def as_csv(rows, name):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={name}.csv"})

@app.route("/download/query/<int:i>")
def download_query(i):
    q = queries()
    if i >= len(q):
        abort(404)
    return as_csv(q[i]["rows"], f"query_{i+1}")

@app.route("/download/data")
def download_data():
    return as_csv(run("SELECT * FROM transactions"), "cleaned_transactions")

if __name__ == "__main__":
    app.run(debug=True)
