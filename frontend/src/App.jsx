import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const STREAM = import.meta.env.VITE_STREAM_URL || "http://localhost:8765/stream.mjpg";

export default function App() {
  const [events, setEvents] = useState([]);
  const [driverState, setDriverState] = useState({ status: "WAITING" });
  const [summary, setSummary] = useState({ total: 0, drowsy: 0, distracted: 0, by_status: {} });
  const [health, setHealth] = useState("checking");
  const [error, setError] = useState("");
  const [streamOnline, setStreamOnline] = useState(false);

  async function refresh() {
    try {
      const [eventResponse, summaryResponse, healthResponse, stateResponse] = await Promise.all([
        fetch(API + "/api/events?limit=50"),
        fetch(API + "/api/summary"),
        fetch(API + "/health"),
        fetch(API + "/api/state"),
      ]);
      if (!eventResponse.ok || !summaryResponse.ok || !healthResponse.ok || !stateResponse.ok) {
        throw new Error("API request failed");
      }
      const [eventData, summaryData, healthData, stateData] = await Promise.all([
        eventResponse.json(),
        summaryResponse.json(),
        healthResponse.json(),
        stateResponse.json(),
      ]);
      setEvents(eventData);
      setSummary(summaryData);
      setHealth(healthData.database);
      setDriverState(stateData);
      setError("");
    } catch (err) {
      setHealth("offline");
      setError(err.message);
    }
  }

  useEffect(() => {
    refresh();
    const timer = setInterval(refresh, 2000);
    return () => clearInterval(timer);
  }, []);

  const chart = Object.entries(summary.by_status || {}).map(([name, value]) => ({ name, value }));
  const latestAlert = events[0];
  const status = driverState.status || "WAITING";
  const statusDescription = {
    DROWSY: "Phát hiện dấu hiệu buồn ngủ",
    DISTRACTED: "Phát hiện dấu hiệu mất tập trung",
    NORMAL: "Tài xế đang ở trạng thái bình thường",
    NO_FACE: "Không phát hiện khuôn mặt trong camera",
    WAITING: "Đang chờ dữ liệu AI",
  }[status] || "Đang cập nhật trạng thái";

  return (
    <main className="shell">
      <header>
        <div>
          <p className="eyebrow">COMPUTER VISION · IOT · REAL TIME</p>
          <h1>Driver Monitoring</h1>
          <p className="sub">Hệ thống giám sát tài xế và cảnh báo mất tập trung</p>
        </div>
        <div className="header-status">
          <span className={health === "connected" ? "online" : "offline"}>● API {health}</span>
          <span className={streamOnline ? "online" : "offline"}>● CAMERA {streamOnline ? "LIVE" : "OFFLINE"}</span>
        </div>
      </header>

      {error && <p className="error">Backend chưa kết nối: {error}</p>}

      <section className="monitor-grid">
        <article className="panel camera-panel">
          <div className="heading">
            <div>
              <h2>Camera tài xế · AI Detection</h2>
              <p>Khung xanh: khuôn mặt · Khung đỏ: điện thoại</p>
            </div>
            <span className={streamOnline ? "live-pill" : "offline-pill"}>{streamOnline ? "● LIVE" : "● WAITING"}</span>
          </div>
          <div className="camera-frame">
            <img src={STREAM} alt="Camera tài xế với khung nhận diện AI" onLoad={() => setStreamOnline(true)} onError={() => setStreamOnline(false)} />
            {!streamOnline && <div className="camera-placeholder"><strong>Chưa nhận được video AI</strong><small>Chạy lệnh: python -m ai_engine.run</small></div>}
          </div>
          <div className="legend">
            <span><i className="face-dot" /> FACE DETECTION</span>
            <span><i className="phone-dot" /> PHONE DETECTION</span>
          </div>
        </article>

        <aside className="side-stack">
          <article className="panel status-panel">
            <p className="eyebrow">REALTIME DRIVER STATUS</p>
            <strong className={"big-status " + status.toLowerCase()}>{status}</strong>
            <p>{statusDescription}</p>
            <small>{driverState.timestamp ? "Cập nhật: " + new Date(driverState.timestamp).toLocaleTimeString() : "Chưa có dữ liệu realtime"}</small>
          </article>

          <article className="panel detection-panel">
            <h2>Nhận diện đối tượng</h2>
            <div className="detect-row"><span><i className="face-dot" /> Khuôn mặt</span><b>{status === "NO_FACE" ? "NOT DETECTED" : status === "WAITING" ? "Chờ camera" : "DETECTED"}</b></div>
            <div className="detect-row"><span><i className="phone-dot" /> Điện thoại</span><b>{driverState.phone_detected ? "DETECTED" : "Chưa ghi nhận"}</b></div>
            <small>Điện thoại được phát hiện trong khung hình; chưa khẳng định người sử dụng.</small>
          </article>

          <article className="panel metric-panel">
            <h2>AI Monitoring</h2>
            <div className="metric"><span>EAR</span><b>{driverState.ear ?? "—"}</b></div>
            <div className="metric"><span>PERCLOS</span><b>{driverState.perclos ?? "—"}</b></div>
            <div className="metric"><span>Eye closure</span><b>{driverState.eye_closed_seconds ?? "—"} s</b></div>
            <div className="metric"><span>Ngáp</span><b>{driverState.yawn ? "Có" : "—"}</b></div>
            <div className="metric"><span>Nhìn lệch</span><b>{driverState.looking_away ? "Có" : "Không"}</b></div>
          </article>
        </aside>
      </section>

      <section className="cards">
        <article><label>Tổng sự kiện · 24h</label><strong>{summary.total}</strong></article>
        <article><label>Cảnh báo buồn ngủ</label><strong className="red">{summary.drowsy}</strong></article>
        <article><label>Mất tập trung</label><strong className="yellow">{summary.distracted}</strong></article>
        <article><label>Trạng thái realtime</label><strong className="state">{status}</strong></article>
      </section>

      <section className="panel">
        <div className="heading">
          <div><h2>Phân bố cảnh báo</h2><p>Thống kê lịch sử cảnh báo 24 giờ gần nhất</p></div>
          <button onClick={refresh}>Làm mới</button>
        </div>
        <div className="chart">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chart}>
              <CartesianGrid strokeDasharray="3 3" stroke="#263348" />
              <XAxis dataKey="name" stroke="#91a0b5" />
              <YAxis allowDecimals={false} stroke="#91a0b5" />
              <Tooltip />
              <Bar dataKey="value" fill="#60a5fa" radius={[5, 5, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>

      <section className="panel">
        <div className="heading">
          <div><h2>Nhật ký cảnh báo</h2><p>Chỉ lưu DROWSY và DISTRACTED; trạng thái bình thường theo dõi riêng ở Realtime Status</p></div>
          <small>{events.length} records · gần nhất {latestAlert ? new Date(latestAlert.timestamp).toLocaleTimeString() : "chưa có"}</small>
        </div>
        <div className="tablewrap">
          <table>
            <thead><tr><th>Thời gian</th><th>Trạng thái</th><th>EAR</th><th>MAR</th><th>PERCLOS</th><th>Ngáp</th><th>Nhìn lệch</th><th>Điện thoại</th></tr></thead>
            <tbody>
              {events.map((event) => (
                <tr key={event.id}>
                  <td>{new Date(event.timestamp).toLocaleString()}</td>
                  <td><b className={"tag " + event.status.toLowerCase()}>{event.status}</b></td>
                  <td>{event.ear ?? "—"}</td>
                  <td>{event.mar ?? "—"}</td>
                  <td>{event.perclos ?? "—"}</td>
                  <td>{event.yawn ? "Có" : "Không"}</td>
                  <td>{event.looking_away ? "Có" : "Không"}</td>
                  <td>{event.phone_detected ? "Có" : "Không"}</td>
                </tr>
              ))}
              {!events.length && <tr><td colSpan="8" className="empty">Chưa có cảnh báo. Hãy khởi động AI Engine.</td></tr>}
            </tbody>
          </table>
        </div>
      </section>

      <footer>Academic prototype · Không thay thế thiết bị an toàn lái xe được chứng nhận.</footer>
    </main>
  );
}
