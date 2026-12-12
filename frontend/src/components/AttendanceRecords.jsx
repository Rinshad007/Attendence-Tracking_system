import { useState } from "react";
import { FiCamera, FiRefreshCw, FiSearch, FiCalendar } from "react-icons/fi";
import AttendanceTable from "./AttendanceTable";
import MarkAttendance from "./MarkAttendance";
import { localDate, useAttendanceData } from "../services/attendanceData";

export default function AttendanceRecords({ allDates = false }) {
  const { records, employees, loading, error, refresh } = useAttendanceData();
  const [selectedDate, setSelectedDate] = useState(allDates ? "" : localDate());
  const [search, setSearch] = useState("");
  const [showCamera, setShowCamera] = useState(false);
  const names = Object.fromEntries(employees.map((employee) => [employee.id, employee.name]));
  const visible = records.filter((record) => (!selectedDate || record.attendance_date === selectedDate)
    && `${names[record.employee_id] || ""} ${record.employee_id}`.toLowerCase().includes(search.toLowerCase()))
    .sort((a, b) => b.attendance_date.localeCompare(a.attendance_date) || b.check_in.localeCompare(a.check_in));

  return <div>
    <div className="page-heading"><div><span className="eyebrow">{allDates ? "YOUR SAVED RECORDS" : "EVERY CHECK-IN COUNTS"}</span><h1>{allDates ? "Attendance history" : "Attendance"}</h1><p>{allDates ? "All your recorded check-ins, in one place." : "Mark attendance with a registered face. See it saved right here."}</p></div><button className="button button-primary" onClick={() => setShowCamera(true)}><FiCamera />Mark attendance</button></div>
    <section className="panel"><div className="records-toolbar"><label className="search-field"><FiSearch /><input aria-label="Search employees" placeholder="Search name or employee ID" value={search} onChange={(event) => setSearch(event.target.value)} /></label><div className="filter-actions"><label className="date-filter"><FiCalendar /><input aria-label="Filter attendance by date" type="date" value={selectedDate} onChange={(event) => setSelectedDate(event.target.value)} /></label><button className="button button-secondary" onClick={() => setSelectedDate("")}>All dates</button><button className="icon-button" aria-label="Refresh attendance" disabled={loading} onClick={refresh}><FiRefreshCw className={loading ? "spin" : ""} /></button></div></div>
      {error ? <div className="notice notice-error" role="alert">{error} <button onClick={refresh}>Retry</button></div> : <AttendanceTable records={visible} employees={employees} loading={loading} emptyText="No records match your filters." />}
      <div className="panel-foot"><span>{loading || error ? "—" : visible.length} record(s)</span><span>Check-ins are saved automatically after a face match.</span></div>
    </section>
    {showCamera && <MarkAttendance onClose={() => setShowCamera(false)} onSaved={refresh} />}
  </div>;
}
