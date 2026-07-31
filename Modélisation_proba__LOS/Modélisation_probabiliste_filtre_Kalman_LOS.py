import pandas as pd
import numpy as np
from filterpy.kalman import KalmanFilter
import os

INPUT_FILE  = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Modélisation_proba__finale\Base_données_LOS.csv"
OUTPUT_FILE = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Modélisation_proba__finale\Base_données_LOS_filtrée.csv"

DT                = 5.0
SESSION_GAP       = 60
OUTLIER_THRESHOLD = 3.0
MAD_SCALE         = 1.4826


# ==================== ESTIMATEURS ROBUSTES ====================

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

def apply_kalman_1d(measurements, var_meas, var_proc, threshold):
    
    n        = len(measurements)
    filtered = measurements.copy().astype(float)
    outliers = 0

    if n == 0:
        return filtered, outliers

    kf   = KalmanFilter(dim_x=1, dim_z=1)
    kf.F = np.array([[1.]])          # modèle statique : x_k = x_{k-1}
    kf.H = np.array([[1.]])
    kf.R = np.array([[var_meas]])
    kf.Q = np.array([[var_proc]])
    kf.P = np.array([[var_meas * 10]])  # initialisation : 10x la variance de mesure
    kf.x = np.array([[measurements[0]]])
    filtered[0] = measurements[0]

    for i in range(1, n):
        kf.predict()
        innovation = measurements[i] - kf.x[0, 0]
        innov_std  = np.sqrt(kf.P[0, 0] + kf.R[0, 0])

        if abs(innovation) > threshold * innov_std:
            filtered[i] = kf.x[0, 0]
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

    df = pd.read_csv(INPUT_FILE, header=None,
                     names=['timestamp', 'datetime', 'rtt_distance_m',
                            'pbr_distance_m', 'real_distance_m'])
    print(f"Donnees chargees : {len(df)} rangings")

    sessions = detect_sessions(df)
    print(f"Sessions detectees : {len(sessions)}\n")

    segments_filtres = []
    total_out_rtt = 0
    total_out_pbr = 0

    for idx, seg in enumerate(sessions):
        n        = len(seg)
        rtt_vals = seg['rtt_distance_m'].values
        pbr_vals = seg['pbr_distance_m'].values

        if n < 3:
            segments_filtres.append(seg.copy())
            print(f"  Session {idx+1:>2} ({n:>4} rangings) : trop courte, ignoree")
            continue

        # --- Paramètres robustes ---
        vm_rtt = var_meas_rtt(rtt_vals)
        vp_rtt = var_proc_robust(rtt_vals)
        vm_pbr = var_meas_pbr(pbr_vals)
        vp_pbr = var_proc_robust(pbr_vals)

        # --- Filtrage 1D ---
        f_rtt, n_out_rtt = apply_kalman_1d(rtt_vals, vm_rtt, vp_rtt, OUTLIER_THRESHOLD)
        f_pbr, n_out_pbr = apply_kalman_1d(pbr_vals, vm_pbr, vp_pbr, OUTLIER_THRESHOLD)

        seg_copy = seg.copy()
        seg_copy['rtt_distance_m'] = f_rtt
        seg_copy['pbr_distance_m'] = f_pbr
        segments_filtres.append(seg_copy)

        total_out_rtt += n_out_rtt
        total_out_pbr += n_out_pbr

        print(f"  Session {idx+1:>2} ({n:>4} rangings) | "
              f"RTT vm={vm_rtt:.4f} vp={vp_rtt:.4f} out={n_out_rtt:>3} | "
              f"PBR vm={vm_pbr:.4f} vp={vp_pbr:.4f} out={n_out_pbr:>3}")

    # --- Reconstruction ---
    cols_keep = ['timestamp', 'datetime', 'rtt_distance_m', 'pbr_distance_m', 'real_distance_m']
    df_out    = pd.concat(segments_filtres).sort_index()
    df_out    = df_out[[c for c in cols_keep if c in df_out.columns]]

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    df_out.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')

    print(f"\nTotal outliers corriges : RTT={total_out_rtt} | PBR={total_out_pbr}")
    print(f"Fichier sauvegarde      : {OUTPUT_FILE}")
    print(f"Dimensions              : {df_out.shape[0]} lignes x {df_out.shape[1]} colonnes")
    print("\nApercu des 5 premieres lignes :")
    print(df_out.head().to_string())

if __name__ == "__main__":
    main()
