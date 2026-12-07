"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { clsx } from "clsx";
import {
  LayoutDashboard,
  Video,
  Brain,
  Settings,
} from "lucide-react";

const NAV_ITEMS = [
  { label: "Dashboard", href: "/", icon: LayoutDashboard },
  { label: "Video Sessions", href: "/sessions", icon: Video },
  { label: "Memory Explorer", href: "/memory", icon: Brain },
  { label: "Settings", href: "/settings", icon: Settings },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed left-0 top-0 h-screen w-56 flex flex-col bg-surface border-r border-border z-40">
      <div className="p-4 border-b border-border">
        <span className="text-lg font-bold text-accent tracking-widest">
          VISTA
        </span>
        <span className="ml-1 text-xs text-text-secondary">v2</span>
      </div>

      <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
        {NAV_ITEMS.map(({ label, href, icon: Icon }) => {
          const isActive =
            href === "/"
              ? pathname === "/"
              : pathname.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              className={clsx(
                "flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-accent/20 text-accent"
                  : "text-text-secondary hover:bg-border hover:text-text-primary"
              )}
            >
              <Icon size={18} />
              {label}
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t border-border">
        <span className="text-xs text-text-secondary">VISTA v2</span>
      </div>
    </aside>
  );
}
