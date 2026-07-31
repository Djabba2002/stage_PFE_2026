import re
import json
from datetime import datetime
import paho.mqtt.client as mqtt


class TWRMQTTListener:

    # Exemple de ligne :
    # 1064    4.99    1035    4.85
    DATA_PATTERN = re.compile(
    r"^\s*(-?\d+)\s+([-+]?\d*\.?\d+)\s+(-?\d+)\s+([-+]?\d*\.?\d+)\s*$"
)
    

    MARKER_LINE = "New TWR"

    def __init__(
        self,
        login,
        password,
        ca_cert="ISRG_Root_X1.pem",
        broker="mqtt4.iot-lab.info",
        port=8883,
        nodes=None,
    ):

        self.login = login
        self.password = password
        self.ca_cert = ca_cert
        self.broker = broker
        self.port = port
        self.nodes = nodes

        # Historique complet
        self.data = {}

        # Dernière distance de chaque nœud
        self.buffer = {}

        self._client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2
        )

        self._client.username_pw_set(self.login, self.password)
        self._client.tls_set(ca_certs=self.ca_cert)

        self._client.on_connect = self._on_connect
        self._client.on_message = self._on_message

    # -----------------------------------------------------
    # Connexion MQTT
    # -----------------------------------------------------

    def start(self):
        self._client.connect(self.broker, self.port, keepalive=60)
        self._client.loop_start()

    def stop(self):
        self._client.loop_stop()
        self._client.disconnect()

    def _topics(self):

        if self.nodes:
            return [
                f"iotlab/{self.login}/{node}/out"
                for node in self.nodes
            ]

        return [f"iotlab/{self.login}/+/out"]

    def _on_connect(self, client, userdata, flags, reason_code, properties):

        print(f"[TWRMQTTListener] Connecté (rc={reason_code})")

        for topic in self._topics():
            client.subscribe(topic)
            print(f"[TWRMQTTListener] Abonné à {topic}")

    # -----------------------------------------------------
    # Réception MQTT
    # -----------------------------------------------------

    def _on_message(self, client, userdata, msg):

        try:

            raw = msg.payload.decode("utf-8", errors="ignore").strip()

            envelope = json.loads(raw)

            node_name = envelope.get(
                "node_id",
                self._extract_node_name(msg.topic)
            )

            payload = envelope.get("payload", "").strip()

            timestamp = envelope.get("timestamp")

            if timestamp is not None:
                timestamp = datetime.fromtimestamp(timestamp)
            else:
                timestamp = datetime.now()

            # Ignorer les lignes "New TWR"
            if payload == self.MARKER_LINE or payload == "":
                return

            match = self.DATA_PATTERN.match(payload)

            if match is None:
                print(f"Ligne ignorée : {payload}")
                return

            raw1, dist1, raw2, dist2 = match.groups()

            dist1 = float(dist1)
            dist2 = float(dist2)

            self._store(
                node_name=node_name,
                timestamp=timestamp,
                dist1=dist1,
                dist2=dist2,
            )

        except Exception as e:
            print(f"Erreur MQTT : {e}")

    # -----------------------------------------------------
    # Sauvegarde
    # -----------------------------------------------------

    def _store(self, node_name, timestamp, dist1, dist2):

        if node_name not in self.data:

            self.data[node_name] = {
                "timestamps": [],
                "dist1": [],
                "dist2": []
            }

        record = self.data[node_name]

        record["timestamps"].append(timestamp)
        record["dist1"].append(dist1)
        record["dist2"].append(dist2)

        # dernière mesure disponible
        self.buffer[node_name] = dist2

        print(
            f"[{node_name}] "
            f"{timestamp.strftime('%H:%M:%S.%f')[:-3]} | "
            f"dist1={dist1:.2f} m | "
            f"dist2={dist2:.2f} m"
        )

    

    def _extract_node_name(self, topic):

        # iotlab/login/dwm1001-9/out
        parts = topic.split("/")

        if len(parts) >= 3:
            return parts[2]

        return "unknown"

    def get_last_value(self, node_name, corrected=True):

        if node_name not in self.buffer:
            return None

        return self.buffer[node_name]

    def get_all_data(self):

        return self.data