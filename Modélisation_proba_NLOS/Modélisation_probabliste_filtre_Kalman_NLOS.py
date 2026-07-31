"""
Filtrage de Kalman par session - Méthode MAD v3
Base de données NLOS (plâtre/cloison, mur brique, individu)
"""

import pandas as pd
import numpy as np
from filterpy.kalman import KalmanFilter
import os

# ==================== CONFIGURATION ====================

INPUT_FILE  = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Modélisation_proba_NLOS\Base_données_NLOS.csv"
OUTPUT_FILE = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Modélisation_proba_NLOS\Base_données_NLOS_filtrée.csv"

DT                = 5.0    # intervalle entre mesures (secondes)
SESSION_GAP       = 60     # gap en secondes pour détecter une nouvelle session
OUTLIER_THRESHOLD = 3.0    # seuil de détection outlier (en sigma)
MAD_SCALE         = 1.4826 # facteur MAD → sigma gaussien


# ==================== ESTIMATEURS ROBUSTES (MAD v3) ====================

def var_meas_rtt(values):
    
    diffs = np.diff(values)
    mad   = np.median(np.abs(diffs - np.median(diffs))) * MAD_SCALE
    return max((mad ** 2) / 2, 1e-4)

def var_meas_pbr(values):
   
    mad = np.median(np.abs(values - np.median(values))) * MAD_SCALE
    return max(mad ** 2, 1e-6)

def var_proc_robust(values):
    
    diffs = np.diff(values)
    mad   = np.median(np.abs(diffs - np.median(diffs))) * MAD_SCALE
    return max(mad ** 2, 1e-6)


# ==================== FILTRE DE KALMAN 1D (cible statique) ====================

def apply_kalman_1d(measurements, var_meas, var_proc, threshold=OUTLIER_THRESHOLD):
    
    n        = len(measurements)
    filtered = measurements.copy().astype(float)
    outliers = 0

    if n == 0:
        return filtered, outliers

    kf   = KalmanFilter(dim_x=1, dim_z=1)
    kf.F = np.array([[1.]])           # modèle statique : x_k = x_{k-1}
    kf.H = np.array([[1.]])
    kf.R = np.array([[var_meas]])
    kf.Q = np.array([[var_proc]])
    kf.P = np.array([[var_meas * 10]])  # initialisation : 10x variance de mesure
    kf.x = np.array([[measurements[0]]])
    filtered[0] = measurements[0]

    for i in range(1, n):
        kf.predict()
        innovation = measurements[i] - kf.x[0, 0]
        innov_std  = np.sqrt(kf.P[0, 0] + kf.R[0, 0])

        if abs(innovation) > threshold * innov_std:
            filtered[i] = kf.x[0, 0]   # remplace par la prédiction
            outliers    += 1
        else:
            kf.update(np.array([[measurements[i]]]))
            filtered[i] = kf.x[0, 0]

    return filtered, outliers


# ==================== DETECTION DES SESSIONS ====================

def detect_sessions(df, gap=SESSION_GAP):
    

    dt_col   = pd.to_datetime(df['datetime'])
    diffs    = dt_col.diff().dt.total_seconds()
    ruptures = df.index[diffs > gap].tolist()
    bornes   = [df.index[0]] + ruptures + [df.index[-1] + 1]
    sessions = []
    for i in range(len(bornes) - 1):
        seg = df.loc[bornes[i]:bornes[i+1] - 1]
        if len(seg) > 0:
            sessions.append(seg)
    return sessions


# ==================== MAIN ====================

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Erreur : fichier introuvable -> {INPUT_FILE}")
        return

    df = pd.read_csv(INPUT_FILE, header=0)
    print(f"Donnees chargees : {len(df)} rangings")
    print(f"Colonnes         : {list(df.columns)}")
    print(f"Distances        : {sorted(df['real_distance'].unique())}")
    print(f"Sources          : {list(df['source'].unique())}")

    sessions = detect_sessions(df)
    print(f"\nSessions detectees : {len(sessions)}\n")

    segments_filtres = []
    total_out_rtt    = 0
    total_out_pbr    = 0

    for idx, seg in enumerate(sessions):
        n        = len(seg)
        rtt_vals = seg['rtt'].values.astype(float)
        pbr_vals = seg['pbr'].values.astype(float)
        dists    = seg['real_distance'].unique()
        sources  = seg['source'].unique()

        if n < 3:
            segments_filtres.append(seg.copy())
            print(f"  Session {idx+1:>2} ({n:>4} rangings) : trop courte, ignoree")
            continue

        # --- Paramètres robustes MAD v3 estimés sur la session ---
        vm_rtt = var_meas_rtt(rtt_vals)
        vp_rtt = var_proc_robust(rtt_vals)
        vm_pbr = var_meas_pbr(pbr_vals)
        vp_pbr = var_proc_robust(pbr_vals)

        # --- Filtrage Kalman 1D ---
        f_rtt, n_out_rtt = apply_kalman_1d(rtt_vals, vm_rtt, vp_rtt)
        f_pbr, n_out_pbr = apply_kalman_1d(pbr_vals, vm_pbr, vp_pbr)

        seg_copy = seg.copy()
        seg_copy['rtt'] = f_rtt
        seg_copy['pbr'] = f_pbr
        segments_filtres.append(seg_copy)

        total_out_rtt += n_out_rtt
        total_out_pbr += n_out_pbr

        print(f"  Session {idx+1:>2} ({n:>4} rangings) | dist={list(dists)} src={list(sources)} | "
              f"RTT vm={vm_rtt:.4f} vp={vp_rtt:.4f} out={n_out_rtt:>3} | "
              f"PBR vm={vm_pbr:.4f} vp={vp_pbr:.4f} out={n_out_pbr:>3}")

    # --- Reconstruction du DataFrame final ---
    df_out = pd.concat(segments_filtres).sort_index()

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    df_out.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')

    print(f"\nTotal outliers corriges : RTT={total_out_rtt} | PBR={total_out_pbr}")
    print(f"Fichier sauvegarde      : {OUTPUT_FILE}")
    print(f"Dimensions              : {df_out.shape[0]} lignes x {df_out.shape[1]} colonnes")
    print("\nApercu des 5 premieres lignes :")
    print(df_out.head().to_string())


if __name__ == "__main__":
    main()
