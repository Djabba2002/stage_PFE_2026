
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Lit des données sur un port série et les publie sur un broker MQTT.

Dépendances :
    pip install pyserial paho-mqtt

Exemple :
    python serial_to_mqtt.py
"""

import time
import serial
import paho.mqtt.client as mqtt

# =========================
# CONFIGURATION
# =========================

SERIAL_PORT = "COM7"          # Windows : COM3 / Linux : /dev/ttyUSB0
BAUDRATE = 115200
TIMEOUT = 1                  # secondes

MQTT_BROKER = "1test.mosquitto.org"
MQTT_PORT = 1883
MQTT_TOPIC = "BCS/serie"

MQTT_USER = ""               # laisser vide si non utilisé
MQTT_PASSWORD = ""

CLIENT_ID = "serial-publisher"

# =========================
# MQTT
# =========================

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connecté au broker MQTT")
    else:
        print(f"Erreur connexion MQTT : {rc}")

client = mqtt.Client(client_id=CLIENT_ID)
client.on_connect = on_connect

if MQTT_USER:
    client.username_pw_set(MQTT_USER, MQTT_PASSWORD)

client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_start()

# =========================
# PORT SÉRIE
# =========================

try:
    ser = serial.Serial(SERIAL_PORT, BAUDRATE, timeout=TIMEOUT)
    print(f"Port série ouvert : {SERIAL_PORT}")

except Exception as e:
    print("Erreur ouverture port série :", e)
    exit(1)

# =========================
# BOUCLE PRINCIPALE
# =========================

try:
    while True:
        if ser.in_waiting > 0:
            ligne = ser.readline().decode("utf-8", errors="ignore").strip()

            if ligne:
                print("Reçu :", ligne)

                # Publication MQTT
                result = client.publish(MQTT_TOPIC, ligne)

                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    print("Publié sur MQTT")
                else:
                    print("Erreur publication MQTT")

        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nArrêt demandé par l'utilisateur")

finally:
    ser.close()
    client.loop_stop()
    client.disconnect()
    print("Programme terminé")

