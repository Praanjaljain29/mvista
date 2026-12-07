"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Plus } from "lucide-react";
import Button from "@/components/shared/Button";

const PAGE_TITLES: Record<string, string> = {
  "/": "Dashboard",
  "/sessions": "Video Sessions",
  "/memory": "Memory Explorer",
  "/settings": "Settings",
};

function getTitle(pathname: string): string {
  if (PAGE_TITLES[pathname]) return PAGE_TITLES[pathname];
  if (pathname.startsWith("/sessions/")) return "Video Workspace";
  return "VISTA";
}

export default function TopBar() {
  const pathname = usePathname();
  const title = getTitle(pathname);

  return (
    <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-border bg-background/80 px-6 backdrop-blur">
      <h1 className="text-sm font-semibold text-text-primary">{title}</h1>
      <Link href="/sessions">
        <Button variant="primary" size="sm">
          <Plus size={14} className="mr-1" />
          New Session
        </Button>
      </Link>
    </header>
  );
}
