import numpy as np
import pandas as pd
from scipy import stats

def distance_by_robust_filter(distances, threshold=3.0):
    
    
    distances = np.array(distances)
    
    # 1. Statistiques de base
    n = len(distances)
    mean = np.mean(distances)
    median = np.median(distances)
    std = np.std(distances)
    
   
    mad = np.median(np.abs(distances - median))
    modified_z_scores = 0.6745 * (distances - median) / mad if mad > 0 else np.zeros_like(distances)
    
    # 3. Filtrage des outliers
    mask = np.abs(modified_z_scores) < threshold
    filtered_distances = distances[mask]
    n_outliers = n - len(filtered_distances)
    
    # 4. Distance finale = médiane des valeurs filtrées
    distance_finale = np.median(filtered_distances)
    
    # 5. Métriques de qualité
    confidence = len(filtered_distances) / n  # Taux de conservation
    dispersion = np.std(filtered_distances)   # Écart-type après filtrage
    
    metrics = {
        'n_measures': n,
        'n_outliers': n_outliers,
        'confidence': confidence,
        'dispersion': dispersion,
        'median_raw': median,
        'mean_raw': mean
    }
    
    return distance_finale, metrics

from collections import deque

def distance_by_sliding_window(distances, window_size=20, jump_threshold=0.5):
    
    
    smoothed = []
    window = deque(maxlen=window_size)
    prev_smoothed = None
    
    for i, d in enumerate(distances):
        window.append(d)
        
        if len(window) >= 3:
            # 1. Moyenne glissante médiane (plus robuste)
            median_window = np.median(list(window))
            
            # 2. Détection de saut
            if prev_smoothed is not None:
                jump = abs(median_window - prev_smoothed)
                if jump > jump_threshold:
                    # C'est un vrai mouvement, on garde la mesure brute
                    current = median_window
                else:
                    # Pas de mouvement, on lisse davantage
                    current = 0.7 * median_window + 0.3 * prev_smoothed
            else:
                current = median_window
            
            smoothed.append(current)
            prev_smoothed = current
        else:
            smoothed.append(d)
    
    # Distance finale = moyenne des dernières valeurs stables
    final_distance = np.median(smoothed[-min(50, len(smoothed)):])
    
    return smoothed, final_distance


def hybrid_distance_estimation(distances, window_size=50, outlier_threshold=3.0):
    
    
    # Étape 1: Filtrage par fenêtre glissante (moyenne glissante robuste)
    windowed_medians = []
    for i in range(len(distances)):
        start = max(0, i - window_size // 2)
        end = min(len(distances), i + window_size // 2)
        window = distances[start:end]
        windowed_medians.append(np.median(window))
    
    # Étape 2: Détection et suppression des outliers sur les médianes lissées
    median_all = np.median(windowed_medians)
    mad = np.median(np.abs(np.array(windowed_medians) - median_all))
    
    if mad > 0:
        z_scores = 0.6745 * (np.array(windowed_medians) - median_all) / mad
        mask = np.abs(z_scores) < outlier_threshold
        filtered = np.array(windowed_medians)[mask]
    else:
        filtered = windowed_medians
    
    # Étape 3: Distance finale = médiane robuste
    final_distance = np.median(filtered)
    
    # Étape 4: Métriques de confiance
    confidence_metrics = {
        'n_total': len(distances),
        'n_kept': len(filtered),
        'rejection_rate': 1 - len(filtered)/len(distances),
        'std_final': np.std(filtered),
        'iqr': np.percentile(filtered, 75) - np.percentile(filtered, 25)
    }
    
    return final_distance, confidence_metrics


# Lecture de vos 3000 distances (depuis votre fichier CSV)


df = pd.read_csv('Mesures_TWR_UWB.csv')
distances = df['distance_corrected'].values  # ou 'distance_raw'

# Application de l'algorithme hybride
final_dist, metrics = hybrid_distance_estimation(distances)

print("=" * 50)
print("RÉSULTAT FINAL - ESTIMATION DE DISTANCE")
print("=" * 50)
print(f"Distance estimée : {final_dist:.3f} mètres")
print("=" * 50)
print("=" * 50)


