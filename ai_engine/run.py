import time,cv2
from ai_engine.config import *
from ai_engine.detectors import DriverDetector
from ai_engine.publisher import send_event
def main():
 cap=cv2.VideoCapture(CAMERA_INDEX)
 if not cap.isOpened(): raise RuntimeError("Cannot open webcam; try CAMERA_INDEX=1")
 detector=DriverDetector(EAR_THRESHOLD,MAR_THRESHOLD,EYE_CLOSED_SECONDS,PERCLOS_WINDOW_SECONDS,PERCLOS_THRESHOLD,YOLO_MODEL); client=None
 try:
  import paho.mqtt.client as mqtt
  client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2); client.connect(MQTT_HOST,MQTT_PORT,60); client.loop_start()
 except Exception as e: print("MQTT offline:",e)
 previous=""; last=0
 try:
  while True:
   ok,frame=cap.read()
   if not ok: break
   event=detector.process(frame); state=event["status"]; now=time.time()
   if state in ("DROWSY","DISTRACTED") and (state!=previous or now-last>5):
    event["source"]="laptop-webcam"; send_event(API_URL,client,MQTT_TOPIC,event); last=now
   previous=state
   color=(0,0,255) if state=="DROWSY" else ((0,165,255) if state=="DISTRACTED" else (0,200,0))
   cv2.putText(frame,f"{state} EAR:{event['ear']} MAR:{event['mar']}",(15,35),cv2.FONT_HERSHEY_SIMPLEX,.6,color,2)
   cv2.putText(frame,f"PERCLOS:{event['perclos']} YAWN:{event['yawn']} AWAY:{event['looking_away']} PHONE:{event['phone_detected']}",(15,68),cv2.FONT_HERSHEY_SIMPLEX,.43,(255,255,255),1)
   cv2.imshow("Driver Monitor AI",frame)
   if cv2.waitKey(1)&255 in (ord("q"),27): break
 finally:
  detector.close(); cap.release(); cv2.destroyAllWindows()
  if client: client.loop_stop(); client.disconnect()
if __name__=="__main__": main()
