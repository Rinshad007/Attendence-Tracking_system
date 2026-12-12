import { FiClock, FiInbox } from "react-icons/fi";
import { formatTime } from "../services/attendanceData";

export default function AttendanceTable({ records, employees, loading, emptyText = "No attendance recorded yet." }) {
  const people = Object.fromEntries(employees.map((employee) => [employee.id, employee]));
  if (loading) return <div className="table-empty" role="status"><span className="loading-dot" />Loading attendance records…</div>;
  if (!records.length) return <div className="table-empty"><FiInbox /><strong>{emptyText}</strong><span>Use Mark attendance to record a registered face.</span></div>;
  return (
    <div className="table-scroll">
      <table className="records-table">
        <thead><tr><th>Employee</th><th>Date</th><th>Check-in</th><th>Check-out</th><th>Status</th></tr></thead>
        <tbody>{records.map((record) => {
          const name = people[record.employee_id]?.name || `Employee #${record.employee_id}`;
          return <tr key={record.id}>
            <td><div className="person"><span className="avatar">{name.slice(0, 2).toUpperCase()}</span><div><strong>{name}</strong><small>EMP-{String(record.employee_id).padStart(3, "0")}</small></div></div></td>
            <td className="date-cell">{new Date(`${record.attendance_date}T00:00:00`).toLocaleDateString([], { month: "short", day: "numeric", year: "numeric" })}</td>
            <td><span className="time-cell"><FiClock />{formatTime(record.check_in)}</span></td>
            <td className="muted">{formatTime(record.check_out)}</td>
            <td><span className={`status-pill ${record.check_out ? "status-complete" : "status-present"}`}><i />{record.check_out ? "Checked out" : record.status}</span></td>
          </tr>;
        })}</tbody>
      </table>
    </div>
  );
}
