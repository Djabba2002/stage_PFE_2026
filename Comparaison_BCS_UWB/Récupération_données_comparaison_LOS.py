import time
import pandas as pd
import numpy as np
from datetime import datetime
from  Sol_hybride_data_extraction import MQTTListener
from Récupération_TWR import TWRMQTTListener
from xgboost import XGBRegressor
import streamlit as st
import os



# ====================== CONFIGURATION ======================

REAL_DISTANCE = 4.8  # mètres, distance réelle constante entre les deux paires de nœuds




# IoT-LAB / TWR
TWR_LOGIN = "djobbi"
TWR_PASSWORD = "cAFFk@Gzgu8aA8e**"
TWR_CA_CERT = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Comparaison_BCS_UWB\isrgrootx1.pem"
TWR_NODES = ["dwm1001-9","dwm1001-10"]          # nœud TWR de référence
TWR_NODE_NAME = "dwm1001-9"        # clé utilisée pour interroger get_last_value()

#Pramétres de la solution_hybride_finale 
MQTT_BROKER = "loraserver.tetaneutral.net"
MQTT_PORT = 1883
MQTT_TOPIC = "BCS-I/RX"

# Chemin du modèle XGBoost
MODEL_PATH=r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Comparaison_BCS_UWB\modèle.json"




OUTPUT_CSV = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Comparaison_BCS_UWB\Base_données_comparaison_BCS_UWB_LOS.csv"





# Durée de collecte et fréquence d'échantillonnage
DURATION_SECONDS = 10800
SAMPLING_PERIOD = 0.5  # secondes entre deux lignes de la base



def load_model(model_path):
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Modèle introuvable : {model_path}")
    model = XGBRegressor()
    model.load_model(model_path)
    return model



class ComparisonDatasetBuilder:
    
    def __init__(self):
        # Listener Bluetooth Channel Sounding (RTT/PBR/hybride via modèle IA)
        
        self.bcs_listener = MQTTListener(MQTT_BROKER,MQTT_PORT,MQTT_TOPIC,MODEL_PATH)

        # Listener UWB TWR (FIT IoT-LAB)
        self.twr_listener = TWRMQTTListener(
            login=TWR_LOGIN,
            password=TWR_PASSWORD,
            ca_cert=TWR_CA_CERT,
            nodes=TWR_NODES,
        )
        self.measurements = []

    def start(self):
        self.bcs_listener.start()
        self.twr_listener.start()
        print("[ComparisonDatasetBuilder] Les deux listeners sont démarrés.")

    def stop(self):
        self.bcs_listener.stop()
        self.twr_listener.stop()
        print("[ComparisonDatasetBuilder] Les deux listeners sont arrêtés.")

    def collect(self, duration=DURATION_SECONDS, period=SAMPLING_PERIOD):
        
        print(f"\nCollecte en cours pendant {duration}s (pas de {period}s)...\n")
        start_time = time.time()

        try:
            while time.time() - start_time <duration:
                bcs_data = self.bcs_listener.get_data()
                twr_dist = self.twr_listener.get_last_value(
                    TWR_NODE_NAME, corrected=True
                )

                if bcs_data and twr_dist is not None:
                    ts = bcs_data["timestamp"]
                    self.measurements.append({
                        "timestamp": ts,
                        "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
                        "rtt": bcs_data["rtt"],
                        "pbr": bcs_data["pbr"],
                        "hybride": bcs_data["hybride"],
                        "twr_distance": twr_dist,
                        "real_distance": REAL_DISTANCE,
                    })
                    print(
                        f"[OK] RTT={bcs_data['rtt']:.3f} | PBR={bcs_data['pbr']:.3f} "
                        f"| Hybride={bcs_data['hybride']:.3f} | TWR={twr_dist:.3f} m"
                    )
                    self.save()
                else:
                    missing = []
                    if not bcs_data:
                        missing.append("BCS")
                    if twr_dist is None:
                        missing.append("TWR")
                    print(f"[ATTENTE] Données manquantes : {', '.join(missing)}")

                time.sleep(period)

        except KeyboardInterrupt:
            print("\nCollecte interrompue par l'utilisateur.")

    def save(self, output_file=OUTPUT_CSV):
        if not self.measurements:
            print("Aucune mesure à sauvegarder.")
            return

        columns_order = [
            "timestamp", "datetime",
            "rtt", "pbr", "hybride",
            "twr_distance", "real_distance",
        ]

        df = pd.DataFrame(self.measurements)
        df = df[columns_order]
        df.to_csv(output_file, index=False, encoding="utf-8")

       
    

def main():
    builder = ComparisonDatasetBuilder()  # passez votre modèle XGBoost si besoin
    builder.start()
    builder.collect(duration=DURATION_SECONDS, period=SAMPLING_PERIOD)
    builder.stop()
    



if __name__ == "__main__":
    main()