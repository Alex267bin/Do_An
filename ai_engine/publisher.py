import json,urllib.request
def send_event(api,mqtt,topic,event):
 try:
  req=urllib.request.Request(api.rstrip("/")+"/api/events",data=json.dumps(event).encode(),headers={"Content-Type":"application/json"},method="POST"); urllib.request.urlopen(req,timeout=2).read()
 except Exception as e: print("API unavailable:",e)
 if mqtt:
  try: mqtt.publish(topic,json.dumps(event))
  except Exception as e: print("MQTT publish failed:",e)
