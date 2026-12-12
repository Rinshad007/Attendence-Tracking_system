import { useEffect, useRef, useState } from "react";
import { FiCamera, FiCheckCircle, FiUser, FiX } from "react-icons/fi";
import api from "../services/api";
import { formatTime } from "../services/attendanceData";

export default function MarkAttendance({ onClose, onSaved }) {
  const dialog = useRef(null);
  const video = useRef(null);
  const stream = useRef(null);
  const active = useRef(true);
  const [ready, setReady] = useState(false);
  const [opening, setOpening] = useState(false);
  const [busy, setBusy] = useState(false);
  const [action, setAction] = useState("check-in");
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  useEffect(() => {
    const element = dialog.current;
    active.current = true;
    element.showModal();
    return () => {
      active.current = false;
      stream.current?.getTracks().forEach((track) => track.stop());
      element.close();
    };
  }, []);

  async function openCamera() {
    setOpening(true);
    setError("");
    try {
      const camera = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480, facingMode: "user" }, audio: false });
      if (!active.current) { camera.getTracks().forEach((track) => track.stop()); return; }
      stream.current = camera;
      video.current.srcObject = camera;
      await video.current.play();
      setReady(true);
    } catch (failure) {
      stream.current?.getTracks().forEach((track) => track.stop());
      setError(failure.name === "NotAllowedError"
        ? "Camera permission was denied. Allow camera access in your browser, then try again."
        : "Could not open the camera. Close other camera windows and try again.");
    } finally { setOpening(false); }
  }

  async function capture() {
    if (!video.current.videoWidth) { setError("The camera is still starting. Please try again."); return; }
    setBusy(true);
    setError("");
    const canvas = document.createElement("canvas");
    const scale = Math.min(1, 640 / video.current.videoWidth);
    canvas.width = Math.round(video.current.videoWidth * scale);
    canvas.height = Math.round(video.current.videoHeight * scale);
    canvas.getContext("2d").drawImage(video.current, 0, 0, canvas.width, canvas.height);
    try {
      const response = await api.post("/attendance/scan", {
        image: canvas.toDataURL("image/jpeg", 0.85).split(",")[1], action,
      });
      if (active.current) {
        setResult(response.data);
        stream.current?.getTracks().forEach((track) => track.stop());
        onSaved();
      }
    } catch (failure) {
      const detail = failure.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Could not save attendance. Check the backend connection and try again.");
    } finally { setBusy(false); }
  }

  return <dialog ref={dialog} className="camera-dialog" onCancel={onClose} aria-labelledby="camera-title">
    <div className="dialog-heading"><div><span className="eyebrow">FACE RECOGNITION</span><h2 id="camera-title">Mark attendance</h2></div><button className="icon-button" aria-label="Close camera" onClick={onClose}><FiX /></button></div>
    {result ? <div className="capture-success" role="status"><FiCheckCircle /><h3>{result.message}</h3><p>{result.employee_name}</p><span>Saved at {formatTime(action === "check-in" ? result.attendance.check_in : result.attendance.check_out)}. Your attendance records are updated.</span><button className="button button-primary" onClick={onClose}>Done</button></div> : <>
      <p className="muted">Use a face already registered in Employees. Your name is identified automatically.</p>
      <fieldset className="scan-mode" disabled={busy}><legend className="sr-only">Attendance action</legend>{["check-in", "check-out"].map((mode) => <label key={mode} className={action === mode ? "selected" : ""}><input type="radio" name="action" value={mode} checked={action === mode} onChange={() => setAction(mode)} />{mode === "check-in" ? "Check in" : "Check out"}</label>)}</fieldset>
      <div className={`camera-preview ${ready ? "camera-ready" : ""}`}>
        <video ref={video} autoPlay muted playsInline aria-label="Live camera preview" />
        {!ready && <div className="camera-placeholder"><FiUser /><strong>Your camera preview</strong><span>Enable your camera to get started.</span></div>}
        <div className="face-guide" aria-hidden="true"><i /><i /><i /><i /></div>
        {ready && <span className="preview-label">Position one face inside the frame</span>}
      </div>
      {error && <p className="notice notice-error" role="alert">{error}</p>}
      <div className="dialog-footer"><span className="muted">One face. Good lighting. All set.</span>{ready ? <button className="button button-primary" disabled={busy} onClick={capture}><FiCamera />{busy ? "Recognizing face…" : "Capture & mark"}</button> : <button className="button button-primary" disabled={opening} onClick={openCamera}><FiCamera />{opening ? "Opening camera…" : "Enable camera"}</button>}</div>
      {busy && <p role="status" className="muted">Comparing with registered faces. This may take a few seconds.</p>}
    </>}
  </dialog>;
}
