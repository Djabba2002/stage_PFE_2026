
import paho.mqtt.client as mqtt
import csv
import re
from datetime import datetime


MQTT_BROKER = "loraserver.tetaneutral.net"
MQTT_PORT = 1883
MQTT_TOPIC = "BCS-I/RX"

CSV_FILENAME = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Base_de_données_BCS_finale\Base_données_LOS_chambre_anécoide.csv"


# VARIABLES GLOBALES POUR LE BUFFER


pending_rtt = None         # Stocke la dernière valeur RTT en attente
pending_pbr = None         # Stocke la dernière valeur PBR en attente
REAL_DISTANCE_METERS = 1.4  #la distance réelle entre les deux noeuds BCS 


# CALLBACKS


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
        print(f"📨 [{datetime.now().strftime('%H:%M:%S')}] BRUT: {payload[:200]}")
        now = datetime.now()
        # Extraction des distances RTT et PBR
        rtt_match = re.search(r'Round-Trip Timing method:\s*([\d\.]+)', payload)
        pbr_match = re.search(r'Phase-Based Ranging method:\s*([\d\.]+)', payload)       
        rtt = float(rtt_match.group(1)) if rtt_match else None
        pbr = float(pbr_match.group(1)) if pbr_match else None
              # Mise à jour du buffer avec les nouvelles valeurs
        if rtt is not None:
            pending_rtt = rtt
            print(f"    RTT reçu: {rtt} m")
        if pbr is not None:
            pending_pbr = pbr
            print(f"    PBR reçu: {pbr} m")
        # Si on a une paire complète (RTT ET PBR), on écrit dans le CSV
        if pending_rtt is not None and pending_pbr is not None:
            with open(CSV_FILENAME, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    now.timestamp(),
                    now.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                    pending_rtt,
                    pending_pbr,
                    REAL_DISTANCE_METERS
                ])
            print(f" {now.strftime('%H:%M:%S')} | ÉCRITURE CSV: RTT={pending_rtt} m | PBR={pending_pbr} m")
            # Réinitialisation du buffer après écriture
            pending_rtt = None
            pending_pbr = None
        else:
            # Attente de la seconde valeur
            print(f"    En attente de la paire complète... (RTT={'OK' if pending_rtt else 'NON'}, PBR={'OK' if pending_pbr else 'NON'})")
    except Exception as e:
        print(f" Erreur: {e}")


# fonction principale 


print("=" * 50)
print(" BCS Data Collector - Récupération des mesures")
print("=" * 50)
print(f" Fichier CSV: {CSV_FILENAME}")
print(f"📡 Topic: {MQTT_TOPIC}")
print(f"🔌 Broker: {MQTT_BROKER}:{MQTT_PORT}")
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
except Exception as e:
    print(f" Erreur de connexion: {e}")