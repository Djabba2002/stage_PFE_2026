import pandas as pd
import numpy as np
from filterpy.kalman import KalmanFilter
from filterpy.common import Q_discrete_white_noise
import os

# ==================== CONFIGURATION ====================

# Chemins des fichiers
INPUT_FILE = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Solution_Hybride\Dataset_train_AI.csv"
OUTPUT_FILE = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Solution_Hybride\base.csv"
# Paramètres du filtre de Kalman
DT = 5.0                               # Intervalle entre mesures (secondes)

# Variances RTT
VAR_MEASUREMENT_RTT = 23.0      # Variance du bruit de mesure RTT
VAR_PROCESS_RTT = 0.85             # Variance du bruit de processus RTT

# Variances PBR
VAR_MEASUREMENT_PBR = 16.0       # Variance du bruit de mesure PBR (plus précis)
VAR_PROCESS_PBR = 0.65              # Variance du bruit de processus PBR

OUTLIER_THRESHOLD = 3.5                # Seuil pour détecter les outliers (en sigma)

# Colonnes finales à conserver
COLUMNS_TO_KEEP = [
    'timestamp',
    'datetime',
    'rtt_distance_m',
    'pbr_distance_m',
    'real_distance_m'
]


# ==================== FONCTION DE FILTRAGE ====================

def apply_kalman_filter_and_replace(measurements, dt=5, var_meas=8.5, 
                                    var_proc=1.8, threshold=3.0):
    
    n = len(measurements)
    filtered = measurements.copy()
    outliers_count = 0
    
    # Initialisation du filtre de Kalman (position + vitesse)
    kf = KalmanFilter(dim_x=2, dim_z=1)
    kf.F = np.array([[1., dt], [0., 1.]])           # Matrice de transition
    kf.H = np.array([[1., 0.]])                     # Matrice d'observation
    kf.R = np.array([[var_meas]])                   # Bruit de mesure
    kf.Q = Q_discrete_white_noise(dim=2, dt=dt, var=var_proc)  # Bruit de processus
    kf.P = np.eye(2) * 100                          # Covariance initiale
    
    # Initialisation avec la première mesure
    kf.x = np.array([[measurements[0]], [0.]])
    filtered[0] = measurements[0]
    
    for i in range(1, n):
        kf.predict()
        
        innovation = measurements[i] - kf.x[0, 0]
        innovation_cov = kf.P[0, 0] + kf.R[0, 0]
        
        # Détection et correction d'outlier
        if abs(innovation) > threshold * np.sqrt(innovation_cov):
            filtered[i] = kf.x[0, 0]                    # Remplacer par la prédiction
            outliers_count += 1
        else:
            kf.update(np.array([[measurements[i]]]))
            filtered[i] = kf.x[0, 0]
    
    return filtered, outliers_count


# méthode principale 

def main():
    # Chargement des données
    if not os.path.exists(INPUT_FILE):
        print(f" Erreur : le fichier {INPUT_FILE} n'existe pas.")
        return
    
    # Attention : ton fichier n'a pas d'en-tête → on le charge sans header
    df = pd.read_csv(INPUT_FILE, header=None,
                     names=['timestamp', 'datetime', 'rtt_distance_m', 
                            'pbr_distance_m', 'real_distance_m'])
    df['rtt_distance_m'] = pd.to_numeric(df['rtt_distance_m'], errors='coerce')
    df['pbr_distance_m'] = pd.to_numeric(df['pbr_distance_m'], errors='coerce')
    df['real_distance_m'] = pd.to_numeric(df['real_distance_m'], errors='coerce')

    df = df.dropna().reset_index(drop=True)
    
    print(f" Données chargées : {len(df)} lignes")

    # ==================== FILTRAGE RTT ====================
    if 'rtt_distance_m' in df.columns:
        rtt_original = df['rtt_distance_m'].values.copy()
        filtered_rtt, n_outliers_rtt = apply_kalman_filter_and_replace(
            rtt_original, 
            dt=DT, 
            var_meas=VAR_MEASUREMENT_RTT, 
            var_proc=VAR_PROCESS_RTT, 
            threshold=OUTLIER_THRESHOLD
        )
        df['rtt_distance_m'] = filtered_rtt
        print(f"✅ RTT : {n_outliers_rtt} outliers corrigés")
    
    # ==================== FILTRAGE PBR ====================
    if 'pbr_distance_m' in df.columns:
        pbr_original = df['pbr_distance_m'].values.copy()
        filtered_pbr, n_outliers_pbr = apply_kalman_filter_and_replace(
            pbr_original, 
            dt=DT, 
            var_meas=VAR_MEASUREMENT_PBR, 
            var_proc=VAR_PROCESS_PBR, 
            threshold=OUTLIER_THRESHOLD
        )
        df['pbr_distance_m'] = filtered_pbr
        print(f" PBR : {n_outliers_pbr} outliers corrigés")

    # Conservation des colonnes demandées
    available_columns = [col for col in COLUMNS_TO_KEEP if col in df.columns]
    df_output = df[available_columns].copy()

    # Sauvegarde
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    df_output.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')
    
    print(f"\n Fichier filtré sauvegardé : {OUTPUT_FILE}")
    print(f"   Dimensions : {df_output.shape[0]} lignes × {df_output.shape[1]} colonnes")
    print("\nAperçu des 5 premières lignes :")
    print(df_output.head().to_string())

    print("\n Traitement terminé avec succès !")


if __name__ == "__main__":
    main()