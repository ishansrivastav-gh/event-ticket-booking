import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const link = ({ isActive }: { isActive: boolean }) =>
  `rounded-lg px-3 py-2 text-sm font-semibold ${isActive ? "bg-ink text-white" : "text-ink-soft hover:bg-white"}`;

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <header className="sticky top-0 z-40 border-b border-line bg-page/90 backdrop-blur">
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-2 gap-y-1 px-4 py-3" aria-label="Main">
        <NavLink to="/" className="mr-auto font-display text-xl font-extrabold tracking-tight">
          Box<span className="text-brand">office</span>
        </NavLink>
        {user ? (
          <>
            <NavLink to="/" end className={link}>Events</NavLink>
            <NavLink to="/bookings" className={link}>My bookings</NavLink>
            {user.role === "admin" && <NavLink to="/admin" className={link}>Admin</NavLink>}
            <span className="hidden px-2 text-sm text-ink-soft sm:inline">{user.name}</span>
            <button
              type="button"
              onClick={() => { logout(); navigate("/login"); }}
              className="rounded-lg px-3 py-2 text-sm font-semibold text-ink-soft hover:bg-white"
            >
              Log out
            </button>
          </>
        ) : (
          <>
            <NavLink to="/login" className={link}>Log in</NavLink>
            <NavLink to="/register" className={link}>Sign up</NavLink>
          </>
        )}
      </nav>
    </header>
  );
}
