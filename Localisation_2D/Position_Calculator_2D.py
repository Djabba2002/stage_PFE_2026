import math


def calculate_position(d, d1, d2):
   
    
    # Vérification des distances
    if d <= 0 or d1 <= 0 or d2 <= 0:
        print(" Erreur : les distances doivent être strictement positives")
        return None, None
    
    
    # Calcul du cosinus de l'angle θ (loi des cosinus)
    # cosθ = (d² + d1² - d2²) / (2 * d * d1)
    cos_theta = (d**2 + d1**2 - d2**2) / (2 * d * d1)
    
    # Limitation du cosinus à l'intervalle [-1, 1] pour éviter les erreurs numériques
    cos_theta = max(-1.0, min(1.0, cos_theta))
    
    # Calcul du sinus de l'angle θ
    # sinθ = sqrt(1 - cos²θ)
    sin_theta = math.sqrt(1 - cos_theta**2)
    
    # Calcul des coordonnées (x, y)
    # x = d1 * sinθ  (projection sur l'axe horizontal)
    # y = d1 * cosθ  (projection sur l'axe vertical)
    x = d1 * sin_theta
    y = d1 * cos_theta
    
    return x, y
