import serial
import logging


class Config: #classe qui permet la configuration des noeuds I et R  dans son protocle expérimental
    
    # Paramètres série (connexion à la carte nRF54L15)
    SERIAL_BAUDRATE = 115200
    SERIAL_TIMEOUT = 1
    
    # Paramètres Channel Sounding
    UPDATE_RATE_HZ = 10           # 10 Hz
    BUFFER_SIZE = 10              # Pour moyenne glissante
    OUTLIER_THRESHOLD = 2.0       # Mètres (écart à la moyenne)
    
    # Mode de fonctionnement
    EXTRACT_MODE = "regex"       
    
    # MQTT
    MQTT_BROKER = "192.168.1.100" # À adapter
    MQTT_PORT = 1883
    MQTT_TOPIC = "locura/bcs/measurements"
    MQTT_QOS = 1
    
    # Fichiers csv qui contiennet des mesures RTT et PBR 
    LOG_LEVEL = logging.INFO
    CSV_FILENAME = "bcs_measurements.csv"
    
    # Commande pour démarrer les mesures (selon firmware)
    START_CMD = "START_CS\n"
    STOP_CMD = "STOP_CS\n"
    STATUS_CMD = "STATUS\n"



def find_nrf_port(vid_pid=None):#Détecte automatiquement le port série de la carte nRF54L15 VID/PID typiques Nordic: 0x1915, 0x52DA
    
    
    ports = serial.tools.list_ports.comports()
    
    for port in ports:
        # Nordic Semiconductor
        if port.vid == 0x1915 :
            return port.device
        
        # Alternative: chercher par description
        if "nRF" in port.description or "BLE" in port.description or "Nordic" in port.description:
            return port.device
    
    return None