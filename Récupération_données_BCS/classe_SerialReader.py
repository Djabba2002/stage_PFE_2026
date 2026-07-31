import logging
import time
import serial


class SerialReader:#lit les donnés du port USB en série 
    
    
    def __init__(self, port, baudrate=115200, timeout=1):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial_conn = None
        self.current_rtt = None
        self.current_pbr = None
    
    def connect(self):#établit une connexion en série avec le port USB 
        
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout
            )
            logging.info(f" Port série ouvert: {self.port}")
            return True
        except Exception as e:
            logging.error(f" Erreur ouverture port série: {e}")
            return False
    
    def disconnect(self):#déconnecte avec le port USB 
        
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()
            logging.info("Port série fermé")
    
    def send_command(self, cmd):#envoie une commande ou une requete à la carte nRF54L15
        
        if self.serial_conn:
            self.serial_conn.write(cmd.encode())
            logging.debug(f"Commande envoyée: {cmd.strip()}")
    
    def read_measurement(self):#lit une ligne et en extrait les valeurs numériques des distances RTT et PBR 
        
        try:
            line = self.serial_conn.readline().decode('utf-8', errors='ignore').strip()
            
            if not line:
                return None, None
            
            # Format 1: "Round-Trip Timing method: 2.45"
            if 'Round-Trip Timing method:' in line:
                value = float(line.split(':')[1].strip())
                return 'rtt', value
            
            # Format 2: "Phase-Based Ranging method: 2.38"
            elif 'Phase-Based Ranging method:' in line:
                value = float(line.split(':')[1].strip())
                return 'pbr', value
            
            # Format 3: "RTT: 2.45, PBR: 2.38" (sur une seule ligne)
            elif 'RTT:' in line and 'PBR:' in line:
                import re
                rtt_match = re.search(r'RTT:\s*([\d\.]+)', line)
                pbr_match = re.search(r'PBR:\s*([\d\.]+)', line)
                if rtt_match and pbr_match:
                    self.current_rtt = float(rtt_match.group(1))
                    self.current_pbr = float(pbr_match.group(1))
                    return 'both', (self.current_rtt, self.current_pbr)
            
            # Format 4: Ligne CSV: "timestamp,rtt,pbr"
            elif ',' in line and len(line.split(',')) >= 3:
                parts = line.split(',')
                try:
                    rtt = float(parts[1])
                    pbr = float(parts[2])
                    return 'both', (rtt, pbr)
                except:
                    pass
            
            return None, None
            
        except UnicodeDecodeError:
            # Données binaires ignorées
            return None, None
        except Exception as e:
            logging.error(f"Erreur lecture série: {e}")
            return None, None
    
    def wait_for_complete_measurement(self, timeout=5.0):#attend 5 secondes pour obtenir une paire de données (RTT+PBR)
        
        
        start_time = time.time()
        rtt = None
        pbr = None
        
        while (time.time() - start_time) < timeout:
            meas_type, value = self.read_measurement()
            
            if meas_type == 'rtt':
                rtt = value
                logging.debug(f"RTT reçu: {rtt}m")
            elif meas_type == 'pbr':
                pbr = value
                logging.debug(f"PBR reçu: {pbr}m")
            elif meas_type == 'both':
                rtt, pbr = value
                return rtt, pbr
            
            if rtt is not None and pbr is not None:
                return rtt, pbr
            
            time.sleep(0.01)
        
        return None


