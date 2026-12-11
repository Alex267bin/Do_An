from collections import deque
import time
import cv2
import numpy as np
import mediapipe as mp

LE=[33,160,158,133,153,144]
RE=[362,385,387,263,373,380]

def d(a,b): return float(np.linalg.norm(np.asarray(a)-np.asarray(b)))
def p(l,i,w,h): return np.array([l[i].x*w,l[i].y*h],dtype=float)
def ratio(l,ids,w,h):
    q=[p(l,i,w,h) for i in ids]; x=d(q[0],q[3])
    return (d(q[1],q[5])+d(q[2],q[4]))/(2*x) if x else 0.
def pose(l,w,h):
    ids=[1,152,33,263,61,291]; image=np.array([p(l,i,w,h) for i in ids],dtype=float)
    model=np.array([(0,0,0),(0,-63,-12),(-43,32,-26),(43,32,-26),(-28,-28,-24),(28,-28,-24)],dtype=float)
    f=float(w); cam=np.array([[f,0,w/2],[0,f,h/2],[0,0,1]],dtype=float)
    ok,r,_=cv2.solvePnP(model,image,cam,np.zeros((4,1)))
    return tuple(float(v) for v in cv2.RQDecomp3x3(cv2.Rodrigues(r)[0])[0]) if ok else (0.,0.,0.)

class DriverDetector:
    def __init__(self,ear=.21,mar=.65,closed_s=2,window=30,threshold=.6,yolo_model=""):
        self.et,self.mt,self.cs,self.win,self.th=ear,mar,closed_s,window,threshold
        self.hist=deque(); self.since=None
        self.mesh=mp.solutions.face_mesh.FaceMesh(max_num_faces=1,refine_landmarks=True,min_detection_confidence=.5,min_tracking_confidence=.5)
        self.yolo=None
        if yolo_model:
            try:
                from ultralytics import YOLO
                self.yolo=YOLO(yolo_model)
                print("YOLO phone detector loaded:",yolo_model)
            except Exception as e: print("YOLO disabled:",e)

    def process(self,frame):
        now=time.monotonic(); h,w=frame.shape[:2]
        r=self.mesh.process(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
        out={"face_detected":False,"face_bbox":None,"phone_detected":False,"phone_boxes":[],"ear":None,"mar":None,
             "perclos":0.,"eye_closed_seconds":0.,"yawn":False,"head_yaw":None,"head_pitch":None,
             "head_roll":None,"looking_away":False,"status":"NO_FACE"}
        if r.multi_face_landmarks:
            l=r.multi_face_landmarks[0].landmark
            xs=[lm.x*w for lm in l]; ys=[lm.y*h for lm in l]
            x1=max(0,int(min(xs))); y1=max(0,int(min(ys))); x2=min(w-1,int(max(xs))); y2=min(h-1,int(max(ys)))
            out["face_bbox"]=[x1,y1,x2,y2]
            cv2.rectangle(frame,(x1,y1),(x2,y2),(0,220,80),2)
            cv2.rectangle(frame,(x1,max(0,y1-25)),(min(w-1,x1+165),y1),(0,145,55),-1)
            cv2.putText(frame,"FACE DETECTED",(x1+5,max(17,y1-7)),cv2.FONT_HERSHEY_SIMPLEX,.48,(255,255,255),1,cv2.LINE_AA)
            ear=(ratio(l,LE,w,h)+ratio(l,RE,w,h))/2
            mar=d(p(l,13,w,h),p(l,14,w,h))/max(1.,d(p(l,78,w,h),p(l,308,w,h)))
            closed=ear<self.et; self.hist.append((now,closed))
            while self.hist and now-self.hist[0][0]>self.win: self.hist.popleft()
            per=sum(v for _,v in self.hist)/max(1,len(self.hist))
            if closed: self.since=self.since or now; duration=now-self.since
            else: self.since=None; duration=0.
            yaw,pitch,roll=pose(l,w,h); away=abs(yaw)>25 or abs(pitch)>25; yawn=mar>self.mt
            out.update(face_detected=True,ear=round(ear,4),mar=round(mar,4),perclos=round(per,4),
                       eye_closed_seconds=round(duration,2),yawn=yawn,head_yaw=round(yaw,2),
                       head_pitch=round(pitch,2),head_roll=round(roll,2),looking_away=away)
        else:
            self.hist.clear(); self.since=None

        if self.yolo:
            try:
                for result in self.yolo(frame,verbose=False,conf=.40):
                    for box in result.boxes:
                        if int(box.cls[0])!=67: continue
                        conf=float(box.conf[0]); x1,y1,x2,y2=map(int,box.xyxy[0].tolist())
                        x1=max(0,x1); y1=max(0,y1); x2=min(w-1,x2); y2=min(h-1,y2)
                        out["phone_boxes"].append([x1,y1,x2,y2,round(conf,3)])
                        cv2.rectangle(frame,(x1,y1),(x2,y2),(0,0,255),3)
                        label=f"PHONE IN USE {conf*100:.1f}%"
                        cv2.rectangle(frame,(x1,max(0,y1-25)),(min(w-1,x1+150),y1),(0,0,190),-1)
                        cv2.putText(frame,label,(x1+5,max(17,y1-7)),cv2.FONT_HERSHEY_SIMPLEX,.48,(255,255,255),1,cv2.LINE_AA)
                out["phone_detected"]=bool(out["phone_boxes"])
            except Exception as e: print("YOLO inference error:",e)

        if out["face_detected"]:
            duration=out["eye_closed_seconds"]; per=out["perclos"]
            out["status"]="DROWSY" if duration>=self.cs or per>=self.th else (
                "DISTRACTED" if out["yawn"] or out["looking_away"] or out["phone_detected"] else "NORMAL")
        return out

    def close(self): self.mesh.close()
