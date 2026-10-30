import Link from "next/link";

export function Header() {
  return (
    <header className="border-b border-borde bg-superficie">
      <div className="mx-auto flex min-h-16 max-w-5xl items-center px-4 sm:px-6">
        <Link
          href="/"
          className="inline-flex min-h-10 items-center rounded-md text-lg font-semibold"
        >
          Belenes Joshua
        </Link>
      </div>
    </header>
  );
}
