import { Outlet } from "react-router-dom";
import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";

export default function DashboardLayout() {
  return <div className="app-shell"><a href="#main-content" className="skip-link">Skip to content</a><Sidebar /><div className="workspace"><Navbar /><main id="main-content" className="page-content" tabIndex={-1}><Outlet /></main><footer className="workspace-footer"><span>Attendance, made personal.</span><span>Powered by face recognition</span></footer></div></div>;
}
