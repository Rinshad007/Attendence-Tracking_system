import { useState } from "react";
import { Link } from "react-router-dom";
import { FiArrowUpRight, FiCamera, FiUsers, FiUserCheck, FiClock, FiLogOut, FiRefreshCw, FiUserPlus, FiCheck, FiMaximize, FiUser } from "react-icons/fi";
import AttendanceTable from "../components/AttendanceTable";
import MarkAttendance from "../components/MarkAttendance";
import { localDate, useAttendanceData } from "../services/attendanceData";

export default function Dashboard() {
  const { employees, records, loading, error, updatedAt, refresh } = useAttendanceData();
  const [showCamera, setShowCamera] = useState(false);
  const today = localDate();
  const todaysRecords = records.filter((record) => record.attendance_date === today);
  const present = new Set(todaysRecords.map((record) => record.employee_id)).size;
  const checkedOut = todaysRecords.filter((record) => record.check_out).length;
  const stats = [
    { label: "Total employees", value: employees.length, detail: "Registered in your workspace", icon: FiUsers, color: "blue" },
    { label: "Checked in today", value: present, detail: "Attendance successfully saved", icon: FiUserCheck, color: "green" },
    { label: "Not checked in", value: Math.max(0, employees.length - present), detail: "No check-in recorded today", icon: FiClock, color: "amber" },
    { label: "Checked out", value: checkedOut, detail: "Completed their day", icon: FiLogOut, color: "purple" },
  ];
  const days = Array.from({ length: 7 }, (_, index) => {
    const date = new Date();
    date.setDate(date.getDate() - 6 + index);
    const key = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
    return { label: date.toLocaleDateString([], { weekday: "short" }), count: new Set(records.filter((record) => record.attendance_date === key).map((record) => record.employee_id)).size, key };
  });
  const maxCount = Math.max(1, ...days.map((day) => day.count));
  const recent = [...todaysRecords].sort((a, b) => b.check_in.localeCompare(a.check_in)).slice(0, 5);

  return <div className="dashboard">
    <div className="page-heading"><div><span className="eyebrow">YOUR DAILY PULSE</span><h1>Attendance overview</h1><p>A clear view of your team, one check-in at a time.</p></div><div className="heading-actions"><button className="button button-secondary" onClick={refresh} disabled={loading}><FiRefreshCw className={loading ? "spin" : ""} /><span>Refresh</span></button><button className="button button-primary" onClick={() => setShowCamera(true)}><FiCamera />Mark attendance</button></div></div>
    {error && <div className="notice notice-error" role="alert">{error} <button onClick={refresh}>Retry</button></div>}
    <div className="stats-grid">{stats.map(({ label, value, detail, icon: Icon, color }) => <section className="stat-card" key={label}><div className="stat-top"><span>{label}</span><span className={`stat-icon ${color}`}><Icon /></span></div><strong className="stat-value">{loading || error ? "—" : value}</strong><p>{detail}</p></section>)}</div>
    <div className="overview-grid">
      <section className="panel activity-panel"><div className="panel-heading"><div><h2>Check-in activity</h2><p>Daily attendance over the last 7 days</p></div><span className="chart-legend"><i />Checked in</span></div>
        {loading ? <div className="chart-placeholder" role="status">Loading activity…</div> : error ? <div className="chart-placeholder">Activity is unavailable. Try refreshing.</div> : <div className="activity-chart" role="img" aria-label={days.map((day) => `${day.label}: ${day.count} check-ins`).join(", ")}><div className="chart-grid" aria-hidden="true"><i /><i /><i /></div>{days.map((day) => <div key={day.key} className={`chart-column ${day.key === today ? "is-today" : ""}`}><span className="bar-number">{day.count}</span><div className="bar-track"><div className="chart-bar" style={{ height: `${day.count / maxCount * 100}%` }} /></div><span className="bar-day">{day.key === today ? "Today" : day.label}</span></div>)}</div>}
        <div className="panel-foot"><FiCheck /><span>Each employee is counted once per day.</span></div>
      </section>
      <section className="scan-card"><div className="scan-card-top"><span className="scan-tag"><span />FACE CHECK-IN</span><FiMaximize /></div><div className="scan-illustration" aria-hidden="true"><span className="scan-ring" /><FiUser /><i className="scan-line" /><span className="scan-tick"><FiCheck /></span></div><h2>Ready to check in?</h2><p>Look at the camera. We’ll match your face to your registered photo.</p><button className="button button-white" onClick={() => setShowCamera(true)}>Mark attendance<FiArrowUpRight /></button><span className="scan-caption">Already checked in? Choose check out.</span></section>
    </div>
    <section className="panel"><div className="panel-heading"><div><h2>Today’s attendance <span className="count-badge">{loading || error ? "—" : todaysRecords.length}</span></h2><p>Your latest saved check-ins</p></div><Link className="text-link" to="/attendance">View all <FiArrowUpRight /></Link></div>{error ? <div className="table-empty">Records are unavailable. Refresh to try again.</div> : <AttendanceTable records={recent} employees={employees} loading={loading} emptyText="Your first check-in starts here." />}<div className="panel-foot"><span className="saved-dot" /><span>{updatedAt && !error ? `Last refreshed at ${updatedAt.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}. Records are saved in your database.` : "Saved records will appear here after check-in."}</span></div></section>
    <div className="onboarding-strip"><span className="onboarding-icon"><FiUserPlus /></span><div><strong>Someone new on the team?</strong><p>Register their face once to make future check-ins simple.</p></div><Link to="/employees" className="button button-secondary">Add employee<FiArrowUpRight /></Link></div>
    {showCamera && <MarkAttendance onClose={() => setShowCamera(false)} onSaved={refresh} />}
  </div>;
}
