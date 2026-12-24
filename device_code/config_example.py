# Copy this file to config.py, fill it in, and never publish config.py.
WIFI_SSID = "my-network"  # 2.4 GHz
WIFI_PASSWORD = "..."

MQTT_HOST = "192.168.1.10"
MQTT_PORT = 1883
MQTT_USER = "epaper1"  # None if the server has no accounts
MQTT_PASSWORD = "..."

BASE_TOPIC = "home/epaper1"  # different for each screen

FAST_REFRESH = True  # False: every refresh is a full one, about 25 s
