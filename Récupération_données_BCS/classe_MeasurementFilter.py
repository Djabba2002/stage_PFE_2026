import statistics
from collections import deque



class MeasurementFilter: #Filtrage des outliers et lissage des mesures
    
    
    def __init__(self, buffer_size=10, outlier_threshold=2.0):
        self.buffer_rtt = deque(maxlen=buffer_size)
        self.buffer_pbr = deque(maxlen=buffer_size)
        self.outlier_threshold = outlier_threshold
        self.buffer_size = buffer_size
    
    def is_outlier(self, value, buffer):#détecte si une valeur est aberrante 
        
        if len(buffer) < 3:
            return False
        
        mean = statistics.mean(buffer)
        if abs(value - mean) > self.outlier_threshold:
            return True
        return False
    
    def smooth(self, value, buffer):#applique une moyenne glissante
        
        buffer.append(value)
        if len(buffer) < 2:
            return value
        return statistics.mean(buffer)
    
    def process(self, rtt_raw, pbr_raw):#traitement de paires de données 
       
        outliers = []
        
        # Détection outliers
        if self.is_outlier(rtt_raw, self.buffer_rtt):
            outliers.append('rtt')
            rtt_filtered = statistics.mean(self.buffer_rtt) if self.buffer_rtt else rtt_raw
        else:
            rtt_filtered = rtt_raw
        
        if self.is_outlier(pbr_raw, self.buffer_pbr):
            outliers.append('pbr')
            pbr_filtered = statistics.mean(self.buffer_pbr) if self.buffer_pbr else pbr_raw
        else:
            pbr_filtered = pbr_raw
        
        # Lissage
        rtt_smoothed = self.smooth(rtt_filtered, self.buffer_rtt)
        pbr_smoothed = self.smooth(pbr_filtered, self.buffer_pbr)
        
        return rtt_smoothed, pbr_smoothed, outliers
    
    def get_confidence(self):#évaluation de la stabilité des mesures avec un score entre  0 et 1
       
        if len(self.buffer_rtt) < 3:
            return 0.5
        
        variance = statistics.variance(list(self.buffer_rtt))
        confidence = max(0.0, min(1.0, 1.0 - (variance / 5.0)))
        return round(confidence, 3)
    

