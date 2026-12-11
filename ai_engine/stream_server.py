"""MJPEG endpoint for the annotated camera feed shown in the web dashboard."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
_lock=threading.Condition()
_latest=None

def publish_frame(frame):
    global _latest
    import cv2
    ok,buf=cv2.imencode(".jpg",frame,[int(cv2.IMWRITE_JPEG_QUALITY),82])
    if ok:
        with _lock:
            _latest=buf.tobytes()
            _lock.notify_all()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/stream.mjpg","/"): self.send_error(404); return
        self.send_response(200)
        self.send_header("Cache-Control","no-cache, no-store")
        self.send_header("Content-Type","multipart/x-mixed-replace; boundary=frame")
        self.end_headers()
        try:
            while True:
                with _lock:
                    _lock.wait_for(lambda:_latest is not None,timeout=10)
                    frame=_latest
                if frame is None: continue
                self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "+str(len(frame)).encode()+b"\r\n\r\n"+frame+b"\r\n")
        except (BrokenPipeError,ConnectionResetError): pass
    def log_message(self,*args): pass

def start_stream_server(host="0.0.0.0",port=8765):
    server=ThreadingHTTPServer((host,port),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    print(f"Camera stream: http://localhost:{port}/stream.mjpg")
    return server
