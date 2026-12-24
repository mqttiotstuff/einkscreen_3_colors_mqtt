# Settings for tests/test_mqtt.py
import os

WIFI_SSID = WIFI_PASSWORD = "test"
MQTT_HOST = "127.0.0.1"
MQTT_PORT = int(os.getenv("MQTT_PORT") or 1883)
MQTT_USER = MQTT_PASSWORD = None
BASE_TOPIC = "test/epaper"
FAST_REFRESH = True
