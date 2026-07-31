from MQTT_listening_2D import MQTTListener
import time
from typing import Tuple



#attribus du MQTT
# CONFIGURATION du serveur broker MQTT
MQTT_BROKER = "loraserver.tetaneutral.net"
MQTT_PORT = 1883
MQTT_TOPIC = "BCS-I/RX"


#chemin local vers le modèle ML 
MODEL_PATH=r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Localisation_2D\modele_xgboost.json"


def localisation_min_max(
    x1: float, y1: float, d1: float,
    x2: float, y2: float, d2: float,
    x3: float, y3: float, d3: float
) -> Tuple[float, float]:
    

    # Bornes sur l'axe X
    xmin = max(x1 - d1, x2 - d2, x3 - d3)
    xmax = min(x1 + d1, x2 + d2, x3 + d3)

    # Bornes sur l'axe Y
    ymin = max(y1 - d1, y2 - d2, y3 - d3)
    ymax = min(y1 + d1, y2 + d2, y3 + d3)

    # Cas où les boîtes ne se croisent pas
    if xmin > xmax or ymin > ymax:
        raise ValueError("Aucune intersection entre les régions Min-Max.")

    # Centre de la région d'intersection
    x = (xmin + xmax) / 2
    y = (ymin + ymax) / 2

    return x, y


listener_1=MQTTListener(MQTT_BROKER,MQTT_PORT,MQTT_TOPIC,MODEL_PATH,0)
listener_1.start()
while listener_1.last_distance is None:
    time.sleep(0.1)

#Absicces 2D des noeuds ancres 
x1,x2,x3=1.3112 ,4.3129 , 3.3259


#Ordonnées 2D des noeuds ancres 
y1,y2,y3=8.5597 ,8.5343 , 6.5313


#Distances prédites par le système hybride entre les ancres et le noeud 43 à localiser 
d1,d2,d3=2.15 , 1.2 , 0.9


# Application de l'algorithme Min-Max
x_mobile, y_mobile = localisation_min_max(
    x1, y1, d1,
    x2, y2, d2,
    x3, y3, d3
)



print(f"Position estimée du nœud mobile : ({x_mobile:.4f}, {y_mobile:.4f})")

