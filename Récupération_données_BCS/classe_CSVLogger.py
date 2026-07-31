import logging
import os
import csv


class CSVLogger:#elle permet le sauvegarde locale des mesures dans un fichier.csv 
    
    
    def __init__(self, filename="bcs_measurements.csv"):
        self.filename = filename
        self._init_file()
    
    def _init_file(self):#crée un fichier.csv et précise les colonnes 
        
        if not os.path.exists(self.filename):
            with open(self.filename, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'timestamp', 'rtt_m', 'pbr_m', 
                    'confidence', 'outliers'
                ])
    
    def log(self, timestamp, rtt, pbr, confidence, outliers):#ajoute les lignes dans le fichier.csv 
        
        try:
            with open(self.filename, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    timestamp,
                    round(rtt, 3),
                    round(pbr, 3),
                    confidence,
                    ','.join(outliers) if outliers else ''
                ])
        except Exception as e:
            logging.error(f"Erreur écriture CSV: {e}")