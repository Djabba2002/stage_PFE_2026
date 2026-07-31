import pandas as pd
import numpy as np
import os
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import matplotlib.pyplot as plt

# ====================== CONFIGURATION ======================
path = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Entrainement_modele_ML\Dataset_train_AI_filtered.csv"
model_dir = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Entrainement_modele_ML"

# Creation du dossier si inexistant
os.makedirs(model_dir, exist_ok=True)

# ====================== CHARGEMENT ======================
df = pd.read_csv(path)
print("Donnees chargees :", df.shape)
cols = [
    "timestamp",
    "rtt_distance_m",
    "pbr_distance_m",
    "real_distance_m"
]
df[cols] = df[cols].apply(pd.to_numeric)

X = df[["rtt_distance_m", "pbr_distance_m"]]
y = df["real_distance_m"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.22, random_state=42
)

# ====================== MODELE ======================
model = XGBRegressor(
    n_estimators=250,
    max_depth=5,
    learning_rate=0.05,
    objective='reg:squarederror',
    random_state=42,
    verbosity=1
)

print("Entrainement du modele en cours...")
model.fit(X_train, y_train)
print("Entrainement termine !")

# ====================== PREDICTION & EVALUATION ======================
y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)

print("\nPerformances du modele :")
print(f"MAE  : {mae:.4f} metres")
print(f"RMSE : {rmse:.4f} metres")
print(f"R²   : {r2:.4f}")

# ====================== IMPORTANCE ======================
for f, imp in zip(X.columns, model.feature_importances_):
    print(f"Importance {f} : {imp:.4f}")

# ====================== FIGURE ======================
plt.figure(figsize=(14, 5))

# Graphique 1 : Reel vs Predi
plt.subplot(1, 3, 1)
plt.scatter(y_test, y_pred, alpha=0.5, color='blue', edgecolors='k', linewidth=0.5)
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
plt.xlabel('Distance reelle (m)')
plt.ylabel('Distance predite (m)')
plt.title(f'Valeurs reelles vs predites\nR² = {r2:.3f}')
plt.grid(True, alpha=0.3)

# Graphique 2 : Distribution des erreurs
plt.subplot(1, 3, 2)
errors = y_test - y_pred
plt.hist(errors, bins=30, color='green', edgecolor='black', alpha=0.7)
plt.xlabel('Erreur de prediction (m)')
plt.ylabel('Frequence')
plt.title(f'Distribution des erreurs\nMAE = {mae:.3f} m')
plt.axvline(x=0, color='red', linestyle='--', lw=2)
plt.grid(True, alpha=0.3)

# Graphique 3 : Importance des caracteristiques
plt.subplot(1, 3, 3)
features = X.columns
importances = model.feature_importances_
indices = np.argsort(importances)
plt.barh(range(len(indices)), importances[indices], color='purple', edgecolor='black')
plt.yticks(range(len(indices)), [features[i] for i in indices])
plt.xlabel('Importance')
plt.title('Importance des caracteristiques')
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(model_dir, "performances_modele.png"), dpi=150)
plt.show()

# ====================== SAUVEGARDE DES MODELES ======================
try:
    # Sauvegarde JSON
    json_path = os.path.join(model_dir, "modele_xgboost.json")
    model.save_model(json_path)
    print(f"\nJSON sauvegarde : {json_path}")
    print(f"Taille : {os.path.getsize(json_path) / 1024:.2f} Ko")
except Exception as e:
    print(f"Erreur sauvegarde JSON : {e}")
