# Bank Customer Transaction Analysis
1. Download fraudTrain.csv from Kaggle (kartik2112/fraud-detection) into this folder.
2. pip install -r requirements.txt
3. python prepare.py fraudTrain.csv
4. python app.py, then open http://127.0.0.1:5000

## Deploy (Render)
Upload to GitHub including bank.db and static/*.png (not the CSV).
New Web Service -> Build: pip install -r requirements.txt -> Start: gunicorn app:app
