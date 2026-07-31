from Localisation_2D.MQTT_listening_2D import MQTTListener
from Localisation_2D.Position_Calculator_2D import(calculate_position)
from Localisation_2D.Grid_Visualisation import LocalizationVisualizer


#attribus du MQTT
# CONFIGURATION du serveur broker MQTT
MQTT_BROKER = "loraserver.tetaneutral.net"
MQTT_PORT = 1883
MQTT_TOPIC_1 = "BCS-N1/RX"
MQTT_TOPIC_2 = "BCS-N2/RX"


#distance initiaux nulles NN1 et NN2
d1,d2=0


#liste_buffer pour détécter si d1 ou d2 varie
buffer_d1=[0]
buffer_d2=[0]


def verif_variation(a,L):
    if L[0]!=a :
        L[0]=a
        return True
    
    else:
        return False 


#chemin local vers le modèle ML 
MODEL_PATH=r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Localisation_2D_3D\modele_xgboost.json"


def main():
    
    visualizer = LocalizationVisualizer() 
    # Démarrer les listeners
    listener_1=MQTTListener(MQTT_BROKER,MQTT_PORT,MQTT_TOPIC_1,MODEL_PATH,d1)
    listener_2=MQTTListener(MQTT_BROKER,MQTT_PORT,MQTT_TOPIC_2,MODEL_PATH,d2)


    listener_1.start() 
    listener_2.start()

    while listener_1.is_running and listener_2.is_running:
     if verif_variation(d1,buffer_d1) or verif_variation(d2,buffer_d2):
        #calcul de la nouvelle position du noeud N
        x, y = calculate_position(4, d1, d2)
        #Afficher la nouvelle position du noeud N
        visualizer.update_position(x, y)
        #Mise à jour du buffer contenur des distances d1 et d2
        buffer_d1.pop()      
        buffer_d1.append(d1)
        buffer_d2.pop()      
        buffer_d2.append(d2)
        # Laisse le visualizer respirer (remplace un sleep bloquant)
        visualizer.wait_for_close(timeout=0.05)  # voir remarque plus bas
        time.sleep(0.05)  # petite pause pour ne pas saturer le CPU

    # Arrêter les listeners
    listener_1.stop()
    listener_2.stop()
    visualizer.wait_for_close()

if __name__ == "__main__":
    import time
    main()