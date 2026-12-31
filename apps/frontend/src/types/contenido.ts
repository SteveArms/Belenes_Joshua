export interface ImagenContenido {
  url: string;
  texto_alternativo: string;
}

/** Nombres de ICONOS en contenido/models.py del backend. */
export type NombreIcono =
  | "Award"
  | "Brush"
  | "Droplets"
  | "Feather"
  | "Gem"
  | "Grid3x3"
  | "Hammer"
  | "Hand"
  | "HandHeart"
  | "Heart"
  | "House"
  | "Leaf"
  | "MapPin"
  | "Package"
  | "Palette"
  | "Ruler"
  | "ShieldCheck"
  | "Sparkles"
  | "Star"
  | "TreePine"
  | "Truck"
  | "Users";

/** Los textos opcionales llegan como cadena vacía. */
export interface PaginaNosotros {
  antetitulo: string;
  titulo: string;
  subtitulo: string;
  imagen_portada: ImagenContenido | null;
  cita_destacada: string;
  autor_cita: string;
  antetitulo_historia: string;
  titulo_historia: string;
  subtitulo_historia: string;
  texto_historia: string;
  antetitulo_proceso: string;
  titulo_proceso: string;
  descripcion_proceso: string;
  antetitulo_valores: string;
  titulo_valores: string;
  mision: string;
  vision: string;
  titulo_compromiso: string;
  texto_compromiso: string;
  antetitulo_equipo: string;
  titulo_equipo: string;
  descripcion_equipo: string;
  antetitulo_llamada_accion: string;
  titulo_llamada_accion: string;
  texto_llamada_accion: string;
  puntos_llamada_accion: string[];
  fecha_actualizacion: string;
}

export interface ValorMarca {
  id: number;
  titulo: string;
  descripcion: string;
  icono: NombreIcono | "";
}

export interface PasoProceso {
  id: number;
  antetitulo: string;
  titulo: string;
  descripcion: string;
  imagen: ImagenContenido | null;
}

export interface MaterialTecnica extends PasoProceso {
  icono: NombreIcono | "";
}

export interface Cifra {
  id: number;
  valor: string;
  etiqueta: string;
  descripcion: string;
}

export interface MiembroEquipo {
  id: number;
  nombre: string;
  cargo: string;
  biografia: string;
  cita: string;
  es_destacado: boolean;
  imagen: ImagenContenido | null;
}

/** GET /api/contenido/nosotros/: solo contenido activo y ya ordenado. */
export interface ContenidoNosotros {
  pagina: PaginaNosotros;
  valores: ValorMarca[];
  pasos: PasoProceso[];
  materiales: MaterialTecnica[];
  cifras: Record<"historia" | "franja" | "fundador", Cifra[]>;
  equipo: MiembroEquipo[];
}
