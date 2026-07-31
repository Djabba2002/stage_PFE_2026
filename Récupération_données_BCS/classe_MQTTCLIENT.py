import logging
import paho.mqtt.client as mqtt
import  json


class MQTTClient: #elle permet la publication des données calculées dans un serveur broker MQTT
     
    
     def __init__(self, broker, port, topic, qos=1):
        self.broker = broker
        self.port = port
        self.topic = topic
        self.qos = qos
        self.client = mqtt.Client()
        self.connected = False
        self._setup_callbacks()
    
     def _setup_callbacks(self):
        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                self.connected = True
                logging.info(f" Connecté au broker MQTT: {self.broker}:{self.port}")
            else:
                self.connected = False
                logging.error(f" Erreur connexion MQTT: code {rc}")
        
        def on_disconnect(client, userdata, rc):
            self.connected = False
            logging.warning(" Déconnecté du broker MQTT")
        
        self.client.on_connect = on_connect
        self.client.on_disconnect = on_disconnect
    
     def connect(self):#établit la connexion au serveur BROKER MQTT
        
        try:
            self.client.connect(self.broker, self.port, 60)
            self.client.loop_start()
            return True
        except Exception as e:
            logging.error(f"Impossible de se connecter au broker: {e}")
            return False
    
     def disconnect(self):#établit la déconnexion du serveur BROKER MQTT
        
        self.client.loop_stop()
        self.client.disconnect()
        logging.info("MQTT déconnecté")
    
     def publish(self, data):#publie les données au format JSON dans le serveur BROKER MQTT
        
        if not self.connected:
            logging.warning("MQTT non connecté, données non publiées")
            return False
        
        try:
            json_data = json.dumps(data)
            self.client.publish(self.topic, json_data, qos=self.qos)
            logging.debug(f" MQTT: {json_data}")
            return True
        except Exception as e:
            logging.error(f"Erreur publication MQTT: {e}")
            return False


