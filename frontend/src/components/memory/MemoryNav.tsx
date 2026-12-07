"use client";
import { useRouter, usePathname, useSearchParams } from "next/navigation";
import { clsx } from "clsx";

const ENTITIES = [
  "frames",
  "observations",
  "clips",
  "events",
  "entities",
  "relationships",
  "evidence",
] as const;

type MemoryEntityType = (typeof ENTITIES)[number];

interface MemoryNavProps {
  current: string;
}

export default function MemoryNav({ current }: MemoryNavProps) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();

  function navigate(entity: MemoryEntityType) {
    const params = new URLSearchParams(searchParams.toString());
    params.set("entity", entity);
    router.push(`${pathname}?${params.toString()}`);
  }

  return (
    <nav className="flex flex-col gap-1 p-2">
      {ENTITIES.map((e) => (
        <button
          key={e}
          onClick={() => navigate(e)}
          className={clsx(
            "rounded-md px-3 py-2 text-left text-sm font-medium transition-colors capitalize",
            current === e
              ? "bg-accent/20 text-accent"
              : "text-text-secondary hover:bg-border hover:text-text-primary"
          )}
        >
          {e}
        </button>
      ))}
    </nav>
  );
}
