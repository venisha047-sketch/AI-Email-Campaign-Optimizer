import { BarChart3, History, Menu, Sparkles, Upload } from "lucide-react";
import { NavLink } from "react-router-dom";
import { useState } from "react";

const links = [
  { to: "/dashboard", label: "Dashboard", icon: BarChart3 },
  { to: "/optimize", label: "New Campaign", icon: Sparkles },
  { to: "/history", label: "History", icon: History },
  { to: "/", label: "Upload Data", icon: Upload }
];

const Header = () => {
  const [open, setOpen] = useState(false);

  return (
    <header className="sticky top-0 z-20 border-b border-white/50 bg-white/80 backdrop-blur-xl">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
        <NavLink className="flex items-center gap-3" to="/dashboard">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-brand-primary text-white shadow-soft">
            <BarChart3 size={22} />
          </div>
          <div>
            <p className="text-sm font-medium text-brand-muted">AI-powered optimization</p>
            <h1 className="text-lg font-semibold text-brand-text">Email Campaign Optimizer</h1>
          </div>
        </NavLink>
        <button className="btn-secondary md:hidden" onClick={() => setOpen((value) => !value)} type="button">
          <Menu size={18} />
        </button>
        <nav className="hidden items-center gap-3 md:flex">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              className={({ isActive }) =>
                `inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-medium transition ${
                  isActive ? "bg-indigo-50 text-brand-primary" : "text-brand-muted hover:text-brand-primary"
                }`
              }
              to={to}
            >
              <Icon size={16} />
              {label}
            </NavLink>
          ))}
        </nav>
      </div>
      {open ? (
        <div className="border-t border-brand-border bg-white px-4 py-3 md:hidden">
          <nav className="flex flex-col gap-2">
            {links.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                className={({ isActive }) =>
                  `inline-flex items-center gap-2 rounded-xl px-4 py-3 text-sm font-medium ${
                    isActive ? "bg-indigo-50 text-brand-primary" : "text-brand-muted"
                  }`
                }
                onClick={() => setOpen(false)}
                to={to}
              >
                <Icon size={16} />
                {label}
              </NavLink>
            ))}
          </nav>
        </div>
      ) : null}
    </header>
  );
};

export default Header;

