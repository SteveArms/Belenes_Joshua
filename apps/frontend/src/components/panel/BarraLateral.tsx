import { MarcaPanel } from "./MarcaPanel";
import { MenuSecciones } from "./MenuSecciones";
import { TarjetaUsuario } from "./TarjetaUsuario";

/** Barra lateral fija desde lg. Por debajo, el menú vive en la barra superior. */
export function BarraLateral() {
  return (
    <aside className="fixed inset-y-0 start-0 z-40 hidden w-64 flex-col luz-marino lg:flex">
      <div className="px-5 pt-6">
        <MarcaPanel />
      </div>
      <nav aria-label="Panel" className="mt-10 flex-1 overflow-y-auto overscroll-contain px-3">
        <p className="mb-3 px-3 text-xs font-semibold tracking-[0.15em] text-dorado-suave uppercase">Gestión</p>
        <MenuSecciones />
      </nav>
      <div className="p-3">
        <TarjetaUsuario />
      </div>
    </aside>
  );
}
