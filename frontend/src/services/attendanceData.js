import { useCallback, useEffect, useState } from "react";
import { getAttendance } from "./attendanceService";
import { getEmployees } from "./employeeService";

export function localDate() {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
}

export function formatTime(time) {
  if (!time) return "—";
  return new Date(`2000-01-01T${time}`).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

export function useAttendanceData() {
  const [employees, setEmployees] = useState([]);
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [updatedAt, setUpdatedAt] = useState(null);

  const load = useCallback(() => Promise.all([getEmployees(), getAttendance()])
    .then(([people, attendance]) => {
      setEmployees(people);
      setRecords(attendance);
      setError("");
      setUpdatedAt(new Date());
    })
    .catch(() => setError("Could not load your records. Check the backend connection and try again."))
    .finally(() => setLoading(false)), []);

  useEffect(() => { load(); }, [load]);
  function refresh() { setLoading(true); return load(); }
  return { employees, records, loading, error, updatedAt, refresh };
}
