import { NavLink } from "react-router-dom";
import { FiGrid, FiUsers, FiCheckSquare, FiClock, FiMaximize, FiCpu } from "react-icons/fi";

const links = [
  { to: "/dashboard", label: "Overview", icon: FiGrid },
  { to: "/employees", label: "Employees", icon: FiUsers },
  { to: "/attendance", label: "Attendance", icon: FiCheckSquare },
  { to: "/reports", label: "History", icon: FiClock },
];

export default function Sidebar() {
  return <aside className="sidebar">
    <NavLink to="/dashboard" className="brand" aria-label="Attend home"><span className="brand-symbol"><FiMaximize /></span><span>attend<span className="brand-dot">.</span><small>FACE RECOGNITION</small></span></NavLink>
    <p className="nav-label">WORKSPACE</p>
    <nav aria-label="Main navigation">{links.map(({ to, label, icon: Icon }) => <NavLink key={to} to={to} className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}><Icon /><span>{label}</span><span className="nav-indicator" /></NavLink>)}</nav>
    <div className="sidebar-bottom"><FiCpu /><div><strong>A face makes it simple.</strong><p>Your local attendance workspace.</p></div></div>
  </aside>;
}
