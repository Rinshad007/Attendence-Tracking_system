import { useState } from "react";
import { FiCamera } from "react-icons/fi";
import api from "../services/api";

export default function EmployeeForm({ onSuccess }) {
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  async function registerEmployee(event) {
    event.preventDefault();
    if (!name.trim()) { setMessage("Please enter an employee name."); return; }
    setLoading(true);
    setMessage("");
    try {
      await api.post("/employees/register-face", { name: name.trim() });
      setName("");
      onSuccess?.();
      setMessage("Employee registered. You can now mark their attendance from the dashboard.");
    } catch (error) {
      const detail = error.response?.data?.detail;
      setMessage(typeof detail === "string" ? detail : "Registration failed. Check your backend connection and try again.");
    } finally { setLoading(false); }
  }

  return <form className="panel employee-form" onSubmit={registerEmployee}><div className="form-copy"><h2>Register a new face</h2><p>In the camera window on this computer, show one face. Press S to save or Q to cancel. Close other camera windows first.</p></div><label className="form-input">Employee name<input required maxLength={100} disabled={loading} placeholder="e.g. Alex Morgan" value={name} onChange={(event) => setName(event.target.value)} /></label><button className="button button-primary" disabled={loading}><FiCamera />{loading ? "Camera window is open…" : "Register face"}</button>{message && <p role="status" style={{ width: "100%" }}>{message}</p>}</form>;
}
