import logging
import datetime
import time
from classe_MeasurementFilter import MeasurementFilter
from classe_Config import Config
from classe_CSVLogger import CSVLogger
from classe_SerialReader import SerialReader
from classe_MQTTCLIENT import MQTTClient



class BCSInitiatorNode:
    
    
     def __init__(self, config=None):
        self.config = config or Config()
        self.running = False
        
        # Composants
        self.serial_reader = None
        self.filter = MeasurementFilter(
            buffer_size=self.config.BUFFER_SIZE,
            outlier_threshold=self.config.OUTLIER_THRESHOLD
        )
        self.mqtt_client =None
        self.csv_logger = CSVLogger(self.config.CSV_FILENAME)
        
        # Statistiques
        self.stats = {
            'measurements': 0,
            'outliers_detected': 0,
            'mqtt_errors': 0,
            'start_time': None
        }
    
     def setup_logging(self):
        """Configure le logging"""
        logging.basicConfig(
            level=self.config.LOG_LEVEL,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('bcs_node.log'),
                logging.StreamHandler()
            ]
        )
    
     def find_serial_port(self):#fonction détecte le port USB en série avec la carte NRF54L15
    
        logging.warning(f" Aucun port détecté, utilisation de {self.config.SERIAL_PORT}")
        return self.config.SERIAL_PORT
    
     def start(self):
        """Démarre le nœud initiateur"""
        self.setup_logging()
        logging.info("=" * 50)
        logging.info(" BCS INITIATEUR NODE - Démarrage")
        logging.info("=" * 50)
        
        # Détection du port série
        serial_port = self.find_serial_port()
        
        # Initialisation série
        self.serial_reader = SerialReader(
            port=serial_port,
            baudrate=self.config.SERIAL_BAUDRATE,
            timeout=self.config.SERIAL_TIMEOUT
        )
        
        if not self.serial_reader.connect():
            logging.error("Impossible de démarrer sans port série")
            return
        
        # Connexion MQTT
        self.mqtt_client.connect()
        
        # Envoi de la commande START à la carte
        time.sleep(2)
        self.serial_reader.send_command(self.config.START_CMD)
        logging.info(" Commande START envoyée à la carte nRF54L15")
        
        self.stats['start_time'] = datetime.now()
        self.running = True
        self._main_loop()
    
     def _main_loop(self):
        """Boucle principale d'acquisition"""
        logging.info(" En attente des mesures Channel Sounding...")
        
        try:
            while self.running:
                # Attend une mesure complète
                measurement = self.serial_reader.wait_for_complete_measurement(timeout=5.0)
                
                if measurement is None:
                    logging.warning(" Pas de mesure reçue depuis 5s, re-synchronisation...")
                    continue
                
                rtt_raw, pbr_raw = measurement
                timestamp = datetime.now().isoformat()
                
                # Filtrage
                rtt, pbr, outliers = self.filter.process(rtt_raw, pbr_raw)
                confidence = self.filter.get_confidence()
                
                # Mise à jour statistiques
                self.stats['measurements'] += 1
                if outliers:
                    self.stats['outliers_detected'] += 1
                
                # Construction du message
                data = {
                    "timestamp": timestamp,
                    "rtt": rtt,
                    "pbr": pbr,
                    "rtt_raw": rtt_raw,
                    "pbr_raw": pbr_raw,
                    "confidence": confidence,
                    "outliers": outliers,
                    "node_role": "initiator"
                }
                
                # Publication MQTT
                if not self.mqtt_client.publish(data):
                    self.stats['mqtt_errors'] += 1
                
                # Sauvegarde CSV
                self.csv_logger.log(timestamp, rtt, pbr, confidence, outliers)
                
                # Affichage (niveau info)
                outlier_str = f"  outliers:{outliers}" if outliers else ""
                logging.info(f" RTT={rtt:.2f}m | PBR={pbr:.2f}m | conf={confidence:.2f}{outlier_str}")
                
                # Afficher stats périodiquement (toutes les 50 mesures)
                if self.stats['measurements'] % 50 == 0:
                    self._print_stats()
                
        except KeyboardInterrupt:
            logging.info("Arrêt demandé par l'utilisateur")
        except Exception as e:
            logging.error(f"Erreur fatale: {e}")
        finally:
            self.stop()
    
     def _print_stats(self):
        """Affiche les statistiques de fonctionnement"""
        if self.stats['start_time']:
            runtime = (datetime.now() - self.stats['start_time']).total_seconds()
            rate = self.stats['measurements'] / runtime if runtime > 0 else 0
            outlier_rate = (self.stats['outliers_detected'] / self.stats['measurements'] * 100) if self.stats['measurements'] > 0 else 0
            
            logging.info("=" * 40)
            logging.info(f" STATS: {self.stats['measurements']} mesures, "
                        f"{rate:.1f} Hz, outliers: {outlier_rate:.1f}%")
            logging.info("=" * 40)
    
     def stop(self):
        """Arrête proprement le nœud"""
        logging.info(" Arrêt du nœud initiateur...")
        self.running = False
        
        # Envoi de la commande STOP
        if self.serial_reader:
            self.serial_reader.send_command(self.config.STOP_CMD)
        
        # Fermetures
        if self.serial_reader:
            self.serial_reader.disconnect()
        
        self.mqtt_client.disconnect()
        
        # Stats finales
        self._print_stats()
        logging.info(" Nœud initiateur arrêté")

        












