import os
CAMERA_INDEX=int(os.getenv("CAMERA_INDEX","0")); EAR_THRESHOLD=float(os.getenv("EAR_THRESHOLD","0.21")); MAR_THRESHOLD=float(os.getenv("MAR_THRESHOLD","0.65"))
EYE_CLOSED_SECONDS=float(os.getenv("EYE_CLOSED_SECONDS","2")); PERCLOS_WINDOW_SECONDS=float(os.getenv("PERCLOS_WINDOW_SECONDS","30")); PERCLOS_THRESHOLD=float(os.getenv("PERCLOS_THRESHOLD","0.60"))
API_URL=os.getenv("API_URL","http://localhost:8000"); MQTT_HOST=os.getenv("MQTT_HOST","localhost"); MQTT_PORT=int(os.getenv("MQTT_PORT","1883")); MQTT_TOPIC=os.getenv("MQTT_TOPIC","driver/alerts"); YOLO_MODEL=os.getenv("YOLO_MODEL","")
