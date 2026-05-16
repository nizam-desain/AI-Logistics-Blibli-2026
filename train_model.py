import pandas as pd
import xgboost as xgb
import joblib

print("🔄 1. Membaca data historis CSV...")
df = pd.read_csv('live_telemetry_blibli.csv.csv')
df['cuaca_buruk'] = pd.to_numeric(df['cuaca_buruk'], errors='coerce').fillna(0).astype(int)
df['macet'] = pd.to_numeric(df['macet'], errors='coerce').fillna(0).astype(int)
df['terlambat'] = pd.to_numeric(df['terlambat'], errors='coerce').fillna(0).astype(int)

print("🧠 2. Melatih Model XGBoost...")
model = xgb.XGBClassifier(eval_metric='logloss')
model.fit(df[['jarak_km', 'cuaca_buruk', 'macet']], df['terlambat'])

print("💾 3. Menyimpan Model ke file .pkl (Model Registry)...")
joblib.dump(model, 'xgboost_model_v1.pkl')

print("✅ Selesai! Model 'xgboost_model_v1.pkl' berhasil dibuat dan siap digunakan di Server API.")