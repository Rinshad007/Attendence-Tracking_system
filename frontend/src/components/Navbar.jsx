import { useLocation } from "react-router-dom";
import { FiCalendar, FiChevronRight } from "react-icons/fi";

const titles = { "/dashboard": "Overview", "/employees": "Employees", "/attendance": "Attendance", "/reports": "History" };
export default function Navbar() {
  const { pathname } = useLocation();
  return <header className="topbar"><div className="breadcrumb"><span>Workspace</span><FiChevronRight /><strong>{titles[pathname] || "Overview"}</strong></div><div className="topbar-date"><FiCalendar /><time>{new Date().toLocaleDateString([], { weekday: "short", month: "short", day: "numeric", year: "numeric" })}</time></div></header>;
}
