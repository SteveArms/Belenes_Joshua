import {
  Award,
  Brush,
  Droplets,
  Feather,
  Gem,
  Grid3x3,
  Hammer,
  Hand,
  HandHeart,
  Heart,
  House,
  Leaf,
  MapPin,
  Package,
  Palette,
  Ruler,
  ShieldCheck,
  Sparkles,
  Star,
  TreePine,
  Truck,
  Users,
  type LucideIcon,
} from "lucide-react";

import type { NombreIcono } from "@/types/contenido";

const ICONOS: Record<NombreIcono, LucideIcon> = {
  Award,
  Brush,
  Droplets,
  Feather,
  Gem,
  Grid3x3,
  Hammer,
  Hand,
  HandHeart,
  Heart,
  House,
  Leaf,
  MapPin,
  Package,
  Palette,
  Ruler,
  ShieldCheck,
  Sparkles,
  Star,
  TreePine,
  Truck,
  Users,
};

export function IconoContenido({ nombre, tamano = 20 }: { nombre: NombreIcono; tamano?: number }) {
  const Icono = ICONOS[nombre];
  return Icono ? <Icono aria-hidden size={tamano} strokeWidth={1.75} /> : null;
}
