import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# ====================== CONFIGURATION ======================
# Positions fixes des ancres
N1_POS = (0, 0)    # Ancre N1
N2_POS = (0, 4)    # Ancre N2

# Position initiale du mobile N
N_POS = (2, 2)     # Position par défaut



# Chemin du modèle XGBoost
MODEL_PATH = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Solution_Hybride\modele_ML.json"




# ====================== CLASSE DE VISUALISATION ======================

class LocalizationVisualizer:
   
    
    def __init__(self):
        
        
        # Création de la figure
        self.fig, self.ax = plt.subplots(figsize=(15, 15))
        
        # Configuration de la grille
        self.ax.set_xlim(-2, 6)
        self.ax.set_ylim(-2, 6)
        self.ax.set_aspect('equal')
        self.ax.grid(True, linestyle='--', alpha=0.5)
        self.ax.set_xlabel('X (mètres)')
        self.ax.set_ylabel('Y (mètres)')
        self.ax.set_title('Localisation 2D - Grille de positionnement')
        
        # Ajout des axes
        self.ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        self.ax.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
        
        # Dessin des ancres
        self.draw_anchors()
        
        # Dessin du mobile (position par défaut)
        self.draw_mobile(N_POS)
        
        # Dessin des distances (cercles)
        self.draw_distance_circles(N_POS)
        
        # Affichage des coordonnées
        self.display_coordinates(N_POS)
        
        # Activation du mode interactif
        plt.ion()
        plt.show()
    
    def draw_anchors(self):
        
        
        # Ancre N1 (0, 0)
        self.ax.plot(N1_POS[0], N1_POS[1], 'bs', markersize=15, label='N1 (0, 0)')
        self.ax.text(N1_POS[0] - 0.5, N1_POS[1] - 0.5, 'N1', fontsize=12, fontweight='bold')
        
        # Ancre N2 (0, 4)
        self.ax.plot(N2_POS[0], N2_POS[1], 'bs', markersize=15, label='N2 (0, 4)')
        self.ax.text(N2_POS[0] - 0.5, N2_POS[1] + 0.3, 'N2', fontsize=12, fontweight='bold')
        
        # Ligne entre N1 et N2 (distance d)
        self.ax.plot([N1_POS[0], N2_POS[0]], [N1_POS[1], N2_POS[1]], 'k--', linewidth=1, alpha=0.5)
        mid_x = (N1_POS[0] + N2_POS[0]) / 2
        mid_y = (N1_POS[1] + N2_POS[1]) / 2
        self.ax.text(mid_x + 0.3, mid_y, 'd = 4.0 m', fontsize=10, color='gray')
        
        self.ax.legend(loc='upper right')
    
    def draw_mobile(self, position):
    
        
        # Supprimer l'ancien point mobile s'il existe
        if hasattr(self, 'mobile_point'):
            self.mobile_point.remove()
        if hasattr(self, 'mobile_text'):
            self.mobile_text.remove()
        
        # Point mobile
        self.mobile_point = self.ax.plot(position[0], position[1], 'ro', markersize=15, label='N (mobile)')[0]
        
        # Étiquette du point mobile
        self.mobile_text = self.ax.text(position[0] + 0.3, position[1] + 0.3, f'N ({position[0]:.2f}, {position[1]:.2f})', 
                                        fontsize=10, color='red', fontweight='bold')
        
        # Mise à jour de la légende
        self.ax.legend(loc='upper right')
    
    
    def update_position(self, x, y):
       
        position = (x, y)
        
        # Mise à jour du point mobile
        self.draw_mobile(position)
        
        # Mise à jour des cercles
        self.draw_distance_circles(position)
        
        # Mise à jour des coordonnées
        self.display_coordinates(position)
        
        # Rafraîchissement de la figure
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()
    
    def wait_for_close(self):
    
        plt.ioff()
        plt.show(block=True)


