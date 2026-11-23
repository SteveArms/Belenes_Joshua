import Image from "next/image";
import Link from "next/link";

/** Logo y nombre de la tienda sobre fondo marino, como en la cabecera de la tienda. */
export function MarcaPanel() {
  return (
    <Link
      href="/panel"
      className="flex min-w-0 items-center gap-3 rounded-md py-1 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-blanco"
    >
      <span className="inline-flex size-11 shrink-0 items-center justify-center rounded-md bg-crema">
        <Image src="/logo.png" alt="" width={40} height={40} className="size-10" />
      </span>
      <span className="flex min-w-0 flex-col">
        <span className="font-serif text-xl leading-none font-bold whitespace-nowrap text-crema">
          Belenes Joshua
        </span>
        <span className="mt-1.5 text-xs leading-none font-semibold tracking-[0.15em] whitespace-nowrap text-dorado-suave uppercase">
          Panel de gestión
        </span>
      </span>
    </Link>
  );
}
