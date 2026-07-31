import argparse
import signal
import sys
import logging
from classe_BCSInitiatorNode import BCSInitiatorNode
from classe_Config import Config




def parse_args():
    """Parse les arguments ligne de commande"""
    parser = argparse.ArgumentParser(description='BCS Initiator Node')
    parser.add_argument('--port', type=str, help='Port série (ex: /dev/ttyUSB0)')
    parser.add_argument('--broker', type=str, help='Adresse broker MQTT')
    parser.add_argument('--debug', action='store_true', help='Mode debug')
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    
    # Configuration
    config = Config()
    
    if args.port:
        config.SERIAL_PORT = args.port
    if args.broker:
        config.MQTT_BROKER = args.broker
    if args.debug:
        config.LOG_LEVEL = logging.DEBUG
    
    # Lancement
    node = BCSInitiatorNode(config)
    
    # Gestion du signal Ctrl+C
    def signal_handler(sig, frame):
        print("\n")
        node.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    node.start()