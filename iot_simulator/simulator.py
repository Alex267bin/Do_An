import os,json
def main():
 import paho.mqtt.client as mqtt
 def on_message(c,u,m):
  try: e=json.loads(m.payload.decode())
  except Exception: print("Invalid event"); return
  s=e.get("status")
  if s=="DROWSY": print("[SIM DEVICE] RED LED ON | BUZZER CONTINUOUS")
  elif s=="DISTRACTED": print("[SIM DEVICE] YELLOW LED ON | BUZZER PULSE")
  else: print("[SIM DEVICE] GREEN LED ON | BUZZER OFF")
  print(json.dumps(e,ensure_ascii=False))
 c=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2); c.on_message=on_message
 c.connect(os.getenv("MQTT_HOST","localhost"),int(os.getenv("MQTT_PORT","1883")),60); c.subscribe(os.getenv("MQTT_TOPIC","driver/alerts")); print("IoT simulator listening"); c.loop_forever()
if __name__=="__main__": main()
