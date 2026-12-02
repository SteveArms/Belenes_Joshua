/** Capacidades del panel; las asigna el backend según los grupos del usuario. */
export type Capacidad =
  | "catalogo.ver"
  | "catalogo.gestionar"
  | "inventario.ver"
  | "inventario.gestionar"
  | "pedidos.gestionar"
  | "clientes.ver"
  | "contacto.gestionar";

/** Alias de los roles de la tienda. */
export type Rol = "administrador" | "catalogo" | "inventario" | "pedidos";

/** Campos de GET /usuarios/yo/ (también en login y registro). */
export interface AccesoPanel {
  /** Staff con algún rol de la tienda. */
  es_personal: boolean;
  roles: Rol[];
  capacidades: Capacidad[];
}
