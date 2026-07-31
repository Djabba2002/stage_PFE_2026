import paho.mqtt.client as mqtt
import csv
import re
from datetime import datetime
import os
from xgboost import XGBRegressor
import numpy as np

# ====================== CONFIGURATION ======================

MQTT_BROKER = "loraserver.tetaneutral.net"
MQTT_PORT = 1883
MQTT_TOPIC = "BCS-I/RX"

CSV_FILENAME = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Solution_Hybride\comparaison_BCS_UWB_LOS.csv"

# Distance réelle entre les deux nœuds BCS 
REAL_DISTANCE_METERS = 4.8

# Chemin du modèle XGBoost entraîné
MODEL_PATH = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Solution_Hybride\modele_ML.json"


# ====================== CHARGEMENT DU MODÈLE ======================

def load_model(model_path):

    if not os.path.exists(model_path):
        print(f" Modèle introuvable : {model_path}")
        print("   La colonne 'distance_hybride_m' ne sera pas ajoutée")
        return None
    try:
        model = XGBRegressor()
        model.load_model(model_path)
        print(f" Modèle chargé depuis : {model_path}")
        return model
    except Exception as e:
        print(f" Erreur chargement modèle : {e}")
        return None

# Chargement du modèle
model = load_model(MODEL_PATH)

# ====================== VARIABLES GLOBALES ======================

pending_rtt = None      # Stocke la dernière valeur RTT en attente
pending_pbr = None      # Stocke la dernière valeur PBR en attente

# ====================== FONCTION DE PRÉDICTION ======================

def predict_distance(rtt, pbr):

    if model is None:
        return None
    try:
        X = np.array([[rtt, pbr]])
        prediction = model.predict(X)[0]
        return float(prediction)
    except Exception as e:
        print(f" Erreur de prédiction : {e}")
        return None

# ====================== CALLBACKS MQTT ======================

def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        print(" Connecté à loraserver.tetaneutral.net:1883")
        client.subscribe(MQTT_TOPIC)
        print(f" Abonné au topic: {MQTT_TOPIC}")
    else:
        print(f" Erreur de connexion (code {rc})")

def on_message(client, userdata, msg):
    global pending_rtt, pending_pbr
    
    try:
        payload = msg.payload.decode('utf-8')
        now = datetime.now()
        
        # Extraction des distances RTT et PBR
        rtt_match = re.search(r'Round-Trip Timing method:\s*([\d\.]+)', payload)
        pbr_match = re.search(r'Phase-Based Ranging method:\s*([\d\.]+)', payload)
        
        rtt = float(rtt_match.group(1)) if rtt_match else None
        pbr = float(pbr_match.group(1)) if pbr_match else None
        
        # Mise à jour du buffer
        if rtt is not None:
            pending_rtt = rtt
            print(f"    RTT reçu: {rtt} m")
        
        if pbr is not None:
            pending_pbr = pbr
            print(f"    PBR reçu: {pbr} m")
        
        # Si on a une paire complète (RTT ET PBR), on écrit dans le CSV
        if pending_rtt is not None and pending_pbr is not None:
            
            # Calcul de la distance hybride avec l'IA
            distance_hybride = predict_distance(pending_rtt, pending_pbr)
            
            # Écriture dans le CSV
            with open(CSV_FILENAME, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    now.timestamp(),                             # Timestamp
                    now.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],    # Date et Heure
                    pending_rtt,                                  # Distance RTT
                    pending_pbr,                                  # Distance PBR
                    distance_hybride if distance_hybride is not None else '',  # Distance hybride (IA)
                    REAL_DISTANCE_METERS                          # Distance réelle
                ])
            
            # Affichage
            hybride_str = f"{distance_hybride:.3f}" if distance_hybride is not None else "N/A"
            print(f" {now.strftime('%H:%M:%S')} | RTT={pending_rtt:.3f} m | PBR={pending_pbr:.3f} m | IA={hybride_str} m | Réelle={REAL_DISTANCE_METERS} m")
            
            # Réinitialisation du buffer
            pending_rtt = None
            pending_pbr = None
            
        else:
            # Attente de la seconde valeur
            print(f"    En attente de la paire complète... (RTT={'OK' if pending_rtt else 'NON'}, PBR={'OK' if pending_pbr else 'NON'})")
            
    except Exception as e:
        print(f" Erreur: {e}")

# ====================== FONCTION PRINCIPALE ======================

print("=" * 50)
print(" BCS Data Collector - Solution Hybride BCS + IA")
print("=" * 50)
print(f" Fichier CSV: {CSV_FILENAME}")
print(f" Topic: {MQTT_TOPIC}")
print(f" Broker: {MQTT_BROKER}:{MQTT_PORT}")
print(f" Distance réelle: {REAL_DISTANCE_METERS} m")
print(f" Modèle IA: {' chargé' if model is not None else ' non chargé'}")
print("=" * 50)
print(" Attente d'une paire RTT + PBR complète avant écriture\n")

# Client MQTT (API v2)
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

try:
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    print(" En attente des messages... (Ctrl+C pour arrêter)\n")
    client.loop_forever()
except KeyboardInterrupt:
    print("\n Arrêt demandé par l'utilisateur")
    client.disconnect()
except Exception as e:
    print(f" Erreur de connexion: {e}")