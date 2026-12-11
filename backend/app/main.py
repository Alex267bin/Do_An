import os
from datetime import datetime,timedelta
from fastapi import Depends,FastAPI,Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine,desc,func,Column,Integer,DateTime,String,Float,Boolean
from sqlalchemy.orm import DeclarativeBase,Session,sessionmaker
from pydantic import BaseModel,ConfigDict
URL=os.getenv("DATABASE_URL","sqlite:///./driver_monitor.db")
engine=create_engine(URL,pool_pre_ping=True,connect_args={"check_same_thread":False} if URL.startswith("sqlite") else {})
SessionLocal=sessionmaker(autoflush=False,autocommit=False,bind=engine)
class Base(DeclarativeBase): pass
class DriverEvent(Base):
 __tablename__="driver_events"
 id=Column(Integer,primary_key=True,index=True); timestamp=Column(DateTime,default=datetime.utcnow,index=True)
 source=Column(String(80),default="laptop-webcam"); status=Column(String(24),index=True)
 ear=Column(Float,nullable=True); mar=Column(Float,nullable=True); perclos=Column(Float,nullable=True); eye_closed_seconds=Column(Float,nullable=True)
 yawn=Column(Boolean,default=False); looking_away=Column(Boolean,default=False); phone_detected=Column(Boolean,default=False)
class EventIn(BaseModel):
 timestamp:datetime|None=None; source:str="laptop-webcam"; status:str
 ear:float|None=None; mar:float|None=None; perclos:float|None=None; eye_closed_seconds:float|None=None
 yawn:bool=False; looking_away:bool=False; phone_detected:bool=False
class EventOut(EventIn):
 id:int; timestamp:datetime
 model_config=ConfigDict(from_attributes=True)
Base.metadata.create_all(engine)
app=FastAPI(title="Driver Monitoring API",version="1.0.0")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:3000","http://localhost:5173"],allow_methods=["*"],allow_headers=["*"])
def db_session():
 db=SessionLocal()
 try: yield db
 finally: db.close()
@app.get("/")
def root(): return {"name":"Driver Monitoring API","docs":"/docs"}
@app.get("/health")
def health(db:Session=Depends(db_session)):
 try: db.query(DriverEvent).limit(1).all(); return {"status":"ok","database":"connected"}
 except Exception: return {"status":"ok","database":"unavailable"}
@app.post("/api/events",response_model=EventOut,status_code=201)
def create_event(data:EventIn,db:Session=Depends(db_session)):
 values=data.model_dump(exclude={"timestamp"}); obj=DriverEvent(**values,timestamp=data.timestamp or datetime.utcnow())
 db.add(obj); db.commit(); db.refresh(obj); return obj
@app.get("/api/events",response_model=list[EventOut])
def events(limit:int=Query(100,ge=1,le=1000),db:Session=Depends(db_session)):
 return db.query(DriverEvent).order_by(desc(DriverEvent.timestamp)).limit(limit).all()
@app.get("/api/summary")
def summary(hours:int=Query(24,ge=1,le=720),db:Session=Depends(db_session)):
 rows=db.query(DriverEvent.status,func.count(DriverEvent.id)).filter(DriverEvent.timestamp>=datetime.utcnow()-timedelta(hours=hours)).group_by(DriverEvent.status).all()
 counts={k:v for k,v in rows}
 return {"hours":hours,"total":sum(counts.values()),"drowsy":counts.get("DROWSY",0),"distracted":counts.get("DISTRACTED",0),"by_status":counts}
