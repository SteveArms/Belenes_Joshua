import { ChevronRight } from "lucide-react";
import Link from "next/link";
import type { ComponentProps, ReactNode } from "react";

interface PropsEnlaceSeccion {
  href: ComponentProps<typeof Link>["href"];
  children: ReactNode;
}

export function EnlaceSeccion({ href, children }: PropsEnlaceSeccion) {
  return (
    <Link
      href={href}
      className="inline-flex min-h-10 shrink-0 items-center gap-1 text-xs font-semibold tracking-wider text-marino-oscuro uppercase underline-offset-4 hover:underline"
    >
      {children}
      <ChevronRight aria-hidden size={16} className="rtl:-scale-x-100" />
    </Link>
  );
}
