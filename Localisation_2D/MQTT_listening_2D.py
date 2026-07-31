import paho.mqtt.client as mqtt
import re
import numpy as np
import os
from xgboost import XGBRegressor
from collections import Counter
from typing import List, Union
import time
import queue
import threading
from filterpy.kalman import KalmanFilter


# CONFIGURATION du serveur broker MQTT
MQTT_BROKER = "loraserver.tetaneutral.net"
MQTT_PORT = 1883
MQTT_TOPIC = "BCS-I/RX"

# Chemin du modèle XGBoost
MODEL_PATH = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Solution_Hybride\modele_ML.json"





#méthode de filtrage localepar le filtre de Kalman  des buffers RTT et PBR avant le passage au modèle ML
def kalman_filter_1d(L):

    if len(L) == 0:
        return

    # Création du filtre de Kalman
    kf = KalmanFilter(dim_x=1, dim_z=1)

    # État initial
    kf.x = np.array([[L[0]]])

    # Matrices du modèle
    kf.F = np.array([[1.]])      # x(k)=x(k-1)
    kf.H = np.array([[1.]])      # mesure directe
    kf.P *= 1000.                # incertitude initiale
    kf.R = np.var(L)
    kf.Q = 1e-4

    # Filtrage
    for i in range(len(L)):
        kf.predict()
        kf.update(np.array([[L[i]]]))
        L[i] = float(kf.x[0, 0])


#méthode qui traite le buffer des distances estimées par le modèle IA au cours de chaque nouvelle ranging pour faire éliminer les outliers et
#  faire converger les valeurs vers la distance réelle
def count(data: List[float]) -> Union[float, None]:
    if not data:
        return None
    if len(data)==1:
       return data[0] 
    if len(data)==2:
       return (data[0]+data[1]-0.0000001)/2
    M=(min(data)+max(data))/2
    for i in range(len(data)-1) :
        if abs(data[i]-M) >0.5 :
            data[i]=M

    counter = Counter(data)
    max_occurrence = max(counter.values())
    T = [valeur for valeur, occ in counter.items() if occ == max_occurrence]
    if len(T) == 1:
        return T[0]
    # Élément de T le plus proche de M
    P = min(T, key=lambda x: abs(x - M))
    if abs(P - M) > 0.5:
        return M
    else:
        return P
    



#méthode boolénne qui permet de saisir si les valeurs bruitées de PBR réalise une variation importante pour détecter si les noeuds se déplacent ou non 

def meme_partie_entiere(L):
    if len(L) <= 4:
        return False
       # ou True selon le comportement souhaité
    partie_entiere = int(L[0])
    for x in L:
        if int(x) != partie_entiere and int(x) != partie_entiere-1 and int(x) != partie_entiere+1 :
            return False
    return True
   
  #modèle qui charge le modèle ML à partir d'un chemin attribut de la classe        
def load_model(model_path):
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Modèle introuvable : {model_path}")
    model = XGBRegressor()
    model.load_model(model_path)
    return model




class MQTTListener:
    
    def __init__(self, broker=MQTT_BROKER ,port=MQTT_PORT,topic=MQTT_TOPIC,chemin=MODEL_PATH,actuel_distance=0):
        self.model = load_model(chemin)#modèle IA chargé du chemin mis en paramètres
        self.broker=broker# l'adresse du serveur broker MQTT
        self.port=port #port du broker MQTT
        self.topic=topic#topic du broker 


        
        
        # Buffers pour filtrage par minimum 
        self.buffer_rtt = []
        self.buffer_pbr = []
        self.buffer_hybride = []
        self.buffer_conteneur=[]
        self.queue=queue.Queue()
        
        # Dernières valeurs traitées pendant le calcul de la distance hybride 
        self.last_rtt = None
        self.last_pbr = None
        self.last_hybride = None
        self.last_distance = None
        self.actuel_distance=actuel_distance
        self.client=None
        self.is_running= False

    def on_connect(self, client, userdata, flags, rc, properties=None):# méthode de connexion , extraction et calcul de la distance hybride suivant l'algorithme déployé
        if rc == 0:
            print(" Connecté au broker MQTT")
            client.subscribe(self.topic)
            print(f" Abonné au topic : {MQTT_TOPIC}")
            self.is_running = True
        else:
            print(f" Erreur de connexion (code {rc})")

    def on_message(self, client, userdata, msg):
        
        try:
            payload = msg.payload.decode('utf-8')
            
            # Extraction des mesures
            rtt_match = re.search(r'Round-Trip Timing method:\s*([\d\.]+)', payload)
            pbr_match = re.search(r'Phase-Based Ranging method:\s*([\d\.]+)', payload)
            
            rtt = float(rtt_match.group(1)) if rtt_match else None
            pbr = float(pbr_match.group(1)) if pbr_match else None

            # Ajout dans les buffers (seulement si la valeur est valide)
            if rtt is not None:
                self.buffer_rtt.append(rtt)
            if pbr is not None:
                self.buffer_pbr.append(pbr)

            # Si on a des valeurs dans les deux buffers → on traite
            if self.buffer_rtt and self.buffer_pbr:

                self.buffer_filter_RTT=self.buffer_rtt[-10:]
                kalman_filter_1d(self.buffer_filter_RTT)
                if len(self.buffer_rtt)==40:
                    self.buffer_rtt=self.buffer_rtt[-10:]
            
                

                self.buffer_filter_PBR=self.buffer_pbr[-10:]
                kalman_filter_1d(self.buffer_filter_PBR)
                if len(self.buffer_pbr)==40:
                    self.buffer_pbr=self.buffer_pbr[-10:]
               
                

                self.last_rtt = np.mean(self.buffer_filter_RTT)
                self.last_pbr = np.mean(self.buffer_filter_PBR)

                # Prédiction avec le modèle ML
                if self.model is not None:
                    try:
                        X = np.array([[self.last_rtt, self.last_pbr]])
                        self.last_hybride = float(self.model.predict(X)[0])
                    except Exception as e:
                        print(f"Erreur prédiction ML : {e}")
                        self.last_hybride = self.last_pbr
                else:
                    self.last_hybride = self.last_pbr

    
                self.buffer_hybride.append(self.last_hybride)
                self.last_distance = count(self.buffer_hybride)
                self.buffer_hybride.pop()
                self.buffer_hybride.append(self.last_distance)
                if len(self.buffer_hybride) >80:
                    self.buffer_hybride=self.buffer_hybride[-40:]
               

        except Exception as e:
            print(f"Erreur traitement message MQTT : {e}")
    def start(self):#méthode pour le lancement de la connexion avec le MQTT
        if self.client is not None:
            return
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        
        try:
            self.client.connect(self.broker, self.port, 60)
            self.client.loop_start()
            self.updater_thread = threading.Thread(target=self._distance_updater_loop, daemon=True)
            self.updater_thread.start()
            print(" Listener MQTT démarré")
        except Exception as e:
            print(f" Erreur connexion MQTT : {e}")
    def stop(self):# méthode pour la déconnexion du MQTT
        if self.client is not None:
            self.client.loop_stop()
            self.client.disconnect()
            self.client = None
            self.is_running = False
            print(" Listener MQTT arrêté")
            self.buffer_rtt = []
            self.buffer_pbr = []
            self.buffer_hybride = []




    def verif_depalcement(self):    #méthode  boolénne qui vérifie si le noeud R s'est déplacé du noued I ou  non 
        self.buffer_conteneur=self.buffer_pbr[-5:]
        return meme_partie_entiere(self.buffer_conteneur)
        


    def calcul_distance(self):#méthode qui renvoit la distance prédite par la solution hybride
      time.sleep(3)#attendre la convergence du buffer des distances filtrées  vers la valeur la plus proche à la distance réelle 
      return self.last_distance






#méthode qui permet de calculer la distance entre les deux noeuds dans un thread verouillé et de retourner le résultat sous format d'un queue(intitulée de la distance , distance)
#cette méthode nous permet de calculer plusieurs distances en parallèle sans perdre le temps de time.sleep(5) en cas de calcul séquentiel
    def calcul_distance_async(self, result_queue: queue.Queue, key: str):
      
        def _worker():
            distance = self.calcul_distance()  # le sleep(3) est ici, isolé
            result_queue.put((key, distance))

        t = threading.Thread(target=_worker, daemon=True)
        t.start()
        return t




    def update_distance_actuel(self):
     if self.verif_depalcement() :
              self.actuel_distance=self.calcul_distance_async(self.queue,"distance_actuelle")  
     else :
         time.sleep(0.5)





    def _distance_updater_loop(self):
     while self.is_running:
        self.update_distance_actuel()

            








       
           


