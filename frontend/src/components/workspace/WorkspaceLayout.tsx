import { ReactNode } from "react";

interface WorkspaceLayoutProps {
  left: ReactNode;
  center: ReactNode;
  right: ReactNode;
}

export default function WorkspaceLayout({
  left,
  center,
  right,
}: WorkspaceLayoutProps) {
  return (
    <div
      className="grid h-[calc(100vh-3.5rem)] overflow-hidden"
      style={{
        gridTemplateColumns: "280px 1fr 380px",
      }}
    >
      <div className="border-r border-border overflow-y-auto bg-surface/50">
        {left}
      </div>
      <div className="overflow-y-auto">{center}</div>
      <div className="border-l border-border overflow-y-auto bg-surface/50">
        {right}
      </div>
    </div>
  );
}
