

## Fichiers à flasher sur les nœuds
- `DecaDuinoTWR_client.ino` : client TWR (calcule la distance)
- `DecaDuinoTWR_server.ino` : serveur TWR (répond avec timestamps)
- `DecaDuinoSender.ino` : émetteur simple
- `DecaDuinoReceiverSniffer.ino` : récepteur simple (sniffer)

## Bibliothèques (dossier libraries/)
- `DecaDuino` : driver UWB (DWM1001)
- `Ranger_frame_codec` : encodage des en‑têtes
- `DATA_frame_codec` : encodage des charges utiles
- `printfToSerial` : affichage formaté
- `base64` : conversion binaire ↔ Base64
- `DWM100x_id` : identifiants des nœuds

## Scripts Python
- `traitement_base_de_données.py` : convertit les logs bruts en CSV structuré
- `calcul_mesure_finale_TWR_UWB.py` : filtre 3000 mesures → distance finale