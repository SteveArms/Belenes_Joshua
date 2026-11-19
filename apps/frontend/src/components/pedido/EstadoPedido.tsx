import type { EstadoPedido as Estado, MetodoEntrega } from "@/types/facturacion";

const PENDIENTE = "bg-dorado-suave text-dorado-oscuro";
const EN_CURSO = "bg-marino text-crema";

interface DatosEstado {
  etiqueta: string;
  clases: string;
  titulo: string;
  descripcion: string;
}

export const ESTADOS: Record<Estado, DatosEstado> = {
  pendiente: {
    etiqueta: "Pendiente",
    clases: PENDIENTE,
    titulo: "¡Pedido registrado!",
    descripcion:
      "Envíanos el pedido por WhatsApp para coordinar el pago (Yape, Plin o transferencia) y la entrega.",
  },
  confirmado: {
    etiqueta: "Confirmado",
    clases: EN_CURSO,
    titulo: "Tu pedido fue confirmado",
    descripcion: "Ya separamos tus piezas. Coordinamos contigo el pago por WhatsApp.",
  },
  pagado: {
    etiqueta: "Pagado",
    clases: EN_CURSO,
    titulo: "Recibimos tu pago",
    descripcion: "Estamos preparando tus piezas con cuidado en el taller.",
  },
  listo_para_recojo: {
    etiqueta: "Listo para recoger",
    clases: EN_CURSO,
    titulo: "Listo para recoger",
    descripcion: "Tu pedido te espera en el local. Trae el código del pedido al recogerlo.",
  },
  enviado: {
    etiqueta: "Enviado",
    clases: EN_CURSO,
    titulo: "Tu pedido va en camino",
    descripcion: "Lo estamos llevando a la dirección de entrega.",
  },
  entregado: {
    etiqueta: "Entregado",
    clases: "bg-olivo-suave text-olivo-oscuro",
    titulo: "Pedido entregado",
    descripcion: "Gracias por llevar nuestras piezas a tu hogar. ¡Feliz Navidad!",
  },
  cancelado: {
    etiqueta: "Cancelado",
    clases: "bg-peligro-suave text-peligro",
    titulo: "Pedido cancelado",
    descripcion: "Este pedido ya no sigue en curso.",
  },
  vencido: {
    etiqueta: "Vencido",
    clases: "bg-linea text-tinta",
    titulo: "Vencido: los productos ya no están reservados",
    descripcion:
      "No coordinamos el pago a tiempo. Si aún quieres las piezas, vuelve a armar tu pedido.",
  },
};

/** Estados del recorrido de un pedido que sigue en curso, según su método de entrega. */
export function recorrido(metodo: MetodoEntrega): Estado[] {
  const preparacion: Estado = metodo === "envio_domicilio" ? "enviado" : "listo_para_recojo";
  return ["pendiente", "confirmado", "pagado", preparacion, "entregado"];
}

export function EstadoPedido({ estado, className = "" }: { estado: Estado; className?: string }) {
  const { etiqueta, clases } = ESTADOS[estado];
  return (
    <span
      className={`inline-flex items-center rounded-sm px-2.5 py-1 text-xs font-semibold tracking-wider whitespace-nowrap uppercase ${clases} ${className}`}
    >
      {etiqueta}
    </span>
  );
}
