
// Bibliothèques standards Arduino
#include <SPI.h>
// Bibliothèques DecaDuino (driver UWB)
#include "DecaDuino.h"
// Bibliothèques de codage/décodage des trames (protocole maison)
#include "Ranger_frame_codec.h"
#include "DATA_frame_codec.h"
// Bibliothèques utilitaires
#include "printfToSerial.h"    // Pour printf() sur le port série
#include "base64.hpp"          // Pour conversion binaire -> texte (debug)
// Bibliothèque d'identification des nœuds
#include "DWM100x_id.h"        // getNodeID(), getDwMacAddrUint64()
// Configuration des rôles
#define ROLE_INITIATOR 0
#define ROLE_RESPONDER 1
// Identifiant du nœud distant (celui avec lequel on fait le ranging)
// À remplacer par le vrai nodeID du nœud distant
#define REMOTE_NODE_ID  101
// Intervalle entre deux ranging (en millisecondes)
#define RANGING_INTERVAL_MS 1000
// Canal UWB (1, 2, 3, 4, 5, 7)
#define UWB_CHANNEL 5
// PRF (16 ou 64 MHz)
#define UWB_PRF 64
// Débit (110KBPS, 850KBPS, 6_8MBPS)
#define UWB_DATARATE DW1000_DATARATE_6_8MBPS
// Longueur du préambule (64, 128, 256, 512, 1024, 1536, 2048, 4096)
#define UWB_PREAMBLE_LEN 128

void setupUWB();
void printNodeInfo();
void twr_ranging_initiator();
void twr_ranging_responder();
void sendRangingRequest();
void sendRangingResponse(uint64_t rx_timestamp);
void sendRangingFinal(uint64_t tx_timestamp, uint64_t rx_timestamp, uint64_t reply_timestamp);
float calculateDistance(uint64_t t1, uint64_t t2, uint64_t t3, uint64_t t4);
void printRangingDetails(int step, const char* description, uint64_t timestamp = 0, float distance = -1);


// VARIABLES GLOBALES

DecaDuino deca;
uint8_t rxBuffer[256];
uint16_t rxLen;
int nodeId;
int remoteId = REMOTE_NODE_ID;
int role = ROLE_INITIATOR;  // Changez ici (0 = initiateur, 1 = réponder)

// Timestamps pour le calcul TWR
uint64_t t1, t2, t3, t4;
float lastDistance = -1;

void setup() {
    // Initialisation du port série
    Serial.begin(115200);
    delay(1000);
    printf("=== PROGRAMME DE RANGING TWR (UWB) ===\n");
    // Lecture de l'identifiant du nœud
    nodeId = getNodeID();
    printNodeInfo();
    
    // Initialisation de l'UWB
    setupUWB();
    
    // Configuration selon le rôle
    if (role == ROLE_INITIATOR) {
        printf("\n*** RÔLE : INITIATEUR (lance les ranging) ***\n");
    } else {
        printf("\n*** RÔLE : RÉPONDER (attend les requêtes) ***\n");
    }
    printf("Démarrage du ranging...\n\n");
}


// INITIALISATION UWB

void setupUWB() {
    printf("[1] Initialisation du module UWB...\n");

    // Initialisation de DecaDuino
    if (!deca.init()) {
        printf("❌ ERREUR: Échec de l'initialisation du DWM1001\n");
        while(1);
    }
    printf(" DecaDuino initialisé\n");
    
    // Configuration du canal
    printf("[2] Configuration UWB...\n");
    deca.setChannel(UWB_CHANNEL);
    deca.setPrf(UWB_PRF);
    deca.setDataRate(UWB_DATARATE);
    deca.setPreambleLength(UWB_PREAMBLE_LEN);

    // Configuration de l'adresse courte (nodeId)
    deca.setShortAddress(nodeId);
    deca.setPanId(0xDECA);

    // Configuration de l'antenne (valeur calibrée)
    deca.useCalibratedAntennaDelay();
    
    // Configuration de la puissance d'émission
    deca.setSmartTxPower(true);
    
    printf("   - Canal: %d\n", UWB_CHANNEL);
    printf("   - PRF: %d MHz\n", UWB_PRF);
    printf("   - Débit: %s\n", DW1000_DATARATE[UWB_DATARATE]);
    printf("   - Préambule: %d\n", UWB_PREAMBLE_LEN);
    printf("   - Adresse courte: %d\n", nodeId);
    
    // Configuration du buffer de réception
    deca.setRxBuffer(rxBuffer, &rxLen, 256);
    
    // Mise en mode réception
    deca.plmeRxEnableRequest();
    
}

void printNodeInfo() {
    printf("\n--- IDENTIFICATION DU NŒUD ---\n");
    printf("Node ID: %d\n", nodeId);
    
    uint64_t mac = getDwMacAddrUint64();
    printf("Adresse MAC UWB: 0x%016llX\n", mac);
    
    uint64_t cpuid = getNrfCpuIdUint64();
    printf("CPUID nRF52: 0x%016llX\n", cpuid);
    
    uint16_t iotlabId = getIotlabID();
    printf("IoT-Lab ID: %d\n", iotlabId);

}

void loop() {
    // Appel obligatoire du moteur DecaDuino (gère les interruptions)
    deca.engine();
    
    if (role == ROLE_INITIATOR) {
        // L'initiateur lance un ranging périodiquement
        static unsigned long lastRanging = 0;
        if (millis() - lastRanging >= RANGING_INTERVAL_MS) {
            lastRanging = millis();
            twr_ranging_initiator();
        }
    } else {
        // Le répondeur attend et répond aux requêtes
        twr_ranging_responder();
    }
    
    // Petit délai pour ne pas saturer
    delay(1000);
}


// TWIN-WAY RANGING - CÔTÉ INITIATEUR


void twr_ranging_initiator() {
    printf("\n🔵 === NOUVELLE SESSION DE RANGING ===\n");
    
    // ÉTAPE 1: Envoi de la requête (poll message)
    printRangingDetails(1, "Envoi de la requête (Poll)");
    sendRangingRequest();
    
    // Attente de la réponse (avec timeout)
    unsigned long timeout = millis() + 500;
    while (!deca.rxFrameAvailable() && millis() < timeout) {
        deca.engine();
        delay(1);
    }
    
    if (!deca.rxFrameAvailable()) {
        printf("❌ TIMEOUT: Pas de réponse reçue\n");
        return;
    }
    
    // Lecture de la réponse
    uint16_t len;
    deca.rxFrameAvailable(rxBuffer, &len);
    uint64_t rx_ts = deca.getLastRxTimestamp();
    
    printRangingDetails(2, "Réponse reçue (Response)", rx_ts);
    
    // Décodage simplifié : on suppose que la réponse contient t2 (timestamp d'arrivée chez le répondeur)
    // Dans un protocole complet, il faudrait décoder une trame STRUCTURÉE avec Ranger_frame_codec
    uint64_t t2 = rx_ts;  // Simplifié : à remplacer par le vrai décodage du timestamp envoyé par le répondeur
    
    // ÉTAPE 3: Envoi du message final
    printRangingDetails(3, "Envoi du message final (Final)");
    sendRangingFinal(t1, t2, rx_ts);
    
    // Calcul de la distance
    float distance = calculateDistance(t1, t2, rx_ts, 0);
    
    printRangingDetails(6, "Distance calculée", 0, distance);
}




void twr_ranging_responder() {
    // Vérifier si une trame est reçue
    if (!deca.rxFrameAvailable()) {
        return;
    }
    
    // Lecture de la trame reçue
    uint16_t len;
    deca.rxFrameAvailable(rxBuffer, &len);
    uint64_t rx_ts = deca.getLastRxTimestamp();
    
    printRangingDetails(1, "Requête reçue (Poll)", rx_ts);
    
    // Stockage du timestamp de réception (t2)
    uint64_t t2 = rx_ts;
    
    // Préparation de la réponse
    printRangingDetails(2, "Envoi de la réponse (Response)");
    sendRangingResponse(t2);
    
    // Attente du message final
    unsigned long timeout = millis() + 500;
    while (!deca.rxFrameAvailable() && millis() < timeout) {
        deca.engine();
        delay(1);
    }
    
    if (deca.rxFrameAvailable()) {
        deca.rxFrameAvailable(rxBuffer, &len);
        uint64_t final_ts = deca.getLastRxTimestamp();
        printRangingDetails(3, "Message final reçu (Final)", final_ts);
        
        // Traitement du message final (contient t1, t3, t4)
        // À décoder avec DATA_frame_codec
    }
}


void sendRangingRequest() {
    // Construction de l'en-tête Ranger
    RangerHeaderStruct_t header;
    header.protocol = Ranger::PROTOCOL_RANGING;
    header.frameType = 0x01;  // Poll request
    header.protocolSeqnum = 0;
    header.C_TX_TS = true;      // On veut le timestamp d'émission
    header.R_TX_PWR = false;
    header.R_ACK_DELAY = false;
    header.R_DATA_DELAY = false;
    
    // Encodage de l'en-tête
    uint8_t txBuffer[128];
    int head = encode(&header, txBuffer, 128);
    
    // Ajout de la charge utile (par exemple, nodeId source)
    txBuffer[head++] = nodeId & 0xFF;
    txBuffer[head++] = (nodeId >> 8) & 0xFF;
    
    // Envoi de la trame
    deca.send(txBuffer, head);
    
    // Récupération du timestamp d'émission (t1)
    t1 = deca.getLastTxTimestamp();
}



void sendRangingResponse(uint64_t rx_timestamp) {
    // Construction de l'en-tête
    RangerHeaderStruct_t header;
    header.protocol = Ranger::PROTOCOL_RANGING;
    header.frameType = 0x02;  // Response
    header.C_TX_TS = true;
    header.C_SCIENCE = true;   // Pour transporter le timestamp reçu
    
    // Encodage de l'en-tête
    uint8_t txBuffer[128];
    int head = encode(&header, txBuffer, 128);
    
    // Ajout du timestamp reçu (t2) dans la charge utile
    // Stocké sur 5 octets (format DW1000)
    encodeUint40(rx_timestamp, &txBuffer[head]);
    head += 5;
    
    // Envoi de la trame
    deca.send(txBuffer, head);
}


// ENVOI DU MESSAGE FINAL (FINAL)
void sendRangingFinal(uint64_t tx_timestamp, uint64_t rx_timestamp, uint64_t reply_timestamp) {
    // Construction de l'en-tête
    RangerHeaderStruct_t header;
    header.protocol = Ranger::PROTOCOL_RANGING;
    header.frameType = 0x03;  // Final
    header.C_TX_TS = true;
    header.C_SCIENCE = true;
    
    // Encodage
    uint8_t txBuffer[128];
    int head = encode(&header, txBuffer, 128);
    
    // Ajout des trois timestamps (t1, t2, t3)
    encodeUint40(tx_timestamp, &txBuffer[head]); head += 5;
    encodeUint40(rx_timestamp, &txBuffer[head]); head += 5;
    encodeUint40(reply_timestamp, &txBuffer[head]); head += 5;
    
    // Envoi
    deca.send(txBuffer, head);
}

// CALCUL DE LA DISTANCE (TWR)


float calculateDistance(uint64_t t1, uint64_t t2, uint64_t t3, uint64_t t4) {
    
    const double C = 299702547.235;  // m/s
    const double TIME_BASE = 15.65e-12;  // secondes par tick (64 GHz)
    
    // Calcul du temps de vol aller-retour
    double round_trip_ticks = (t3 - t1) - (t3 - t2);
    double distance = C * round_trip_ticks * TIME_BASE / 2.0;
    
    return distance;
}
// AFFICHAGE DÉTAILLÉ DES 6 RANGS
void printRangingDetails(int step, const char* description, uint64_t timestamp, float distance) {
    printf("\n┌─────────────────────────────────────────┐\n");
    printf("│ RANG %d/6                                    │\n", step);
    printf("├─────────────────────────────────────────┤\n");
    printf("│ Action: %-36s │\n", description);
    
    if (timestamp != 0) {
        printf("│ Timestamp: 0x%014llX                      │\n", timestamp);
    }
    
    if (distance >= 0) {
        printf("│ Distance: %.2f mètres                     │\n", distance);
    }
    
    printf("└─────────────────────────────────────────┘\n");
}

void printRangingSummary(float distance, int successRate) {
    printf("\n");
    printf("╔═════════════════════════════════════════════╗\n");
    printf("║           RÉCAPITULATIF DU RANGING          ║\n");
    printf("╠═════════════════════════════════════════════╣\n");
    printf("║ Nœud local : %-37d ║\n", nodeId);
    printf("║ Nœud distant: %-37d ║\n", remoteId);
    printf("║ Distance estimée: %-30.2f m ║\n", distance);
    printf("║ Taux de succès: %-34d%% ║\n", successRate);
    printf("╚═════════════════════════════════════════════╝\n");
}