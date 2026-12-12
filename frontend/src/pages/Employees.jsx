import { useEffect, useState } from "react";
import { FiUsers, FiRefreshCw } from "react-icons/fi";
import { getEmployees } from "../services/employeeService";
import EmployeeForm from "../components/EmployeeForm";
import api from "../services/api";

export default function Employees() {
  const [employees, setEmployees] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  function loadEmployees() {
    return getEmployees().then((people) => { setEmployees(people); setError(""); })
      .catch(() => setError("Could not load employees. Start the backend and try again."))
      .finally(() => setLoading(false));
  }
  useEffect(() => { loadEmployees(); }, []);
  return <div><div className="page-heading"><div><span className="eyebrow">FAMILIAR FACES</span><h1>Employees</h1><p>Register a face once. Make every check-in easier.</p></div><button className="button button-secondary" onClick={loadEmployees} disabled={loading}><FiRefreshCw />Refresh</button></div><EmployeeForm onSuccess={loadEmployees} />
    <section className="panel"><div className="panel-heading"><div><h2>Registered employees <span className="count-badge">{loading || error ? "—" : employees.length}</span></h2><p>These faces are used to recognize attendance.</p></div><FiUsers className="muted" /></div>
      {error ? <div role="alert" className="notice notice-error">{error} <button onClick={loadEmployees}>Retry</button></div> : loading ? <div className="table-empty" role="status">Loading employees…</div> : <div className="table-scroll"><table className="records-table"><thead><tr><th>Employee</th><th>Employee ID</th><th>Face registration</th></tr></thead><tbody>{employees.map((employee) => <tr key={employee.id}><td><div className="person">{employee.image_path ? <img className="employee-photo" src={`${api.defaults.baseURL}/images/${encodeURIComponent(employee.image_path.split(/[\\/]/).pop())}`} alt="" /> : <span className="avatar">{employee.name.slice(0, 2).toUpperCase()}</span>}<strong>{employee.name}</strong></div></td><td className="muted">EMP-{String(employee.id).padStart(3, "0")}</td><td><span className={`status-pill ${employee.image_path ? "status-present" : "status-complete"}`}><i />{employee.image_path ? "Photo registered" : "No photo"}</span></td></tr>)}</tbody></table>{employees.length === 0 && <div className="table-empty"><FiUsers /><strong>No employees yet</strong><span>Register your first face using the form above.</span></div>}</div>}
    </section></div>;
}
