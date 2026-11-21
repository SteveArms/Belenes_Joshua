import { NextResponse, type NextRequest } from "next/server";

// "refresh" nunca llega aquí (su path es /api/usuarios/token/) y "access" caduca a los
// 15 minutos; "sesion" la pone el backend mientras haya un refresh vigente.
const COOKIES_DE_SESION = ["access", "refresh", "sesion"];

/**
 * Manda a /login a quien no tiene ninguna cookie de sesión. No valida el token:
 * eso lo hace el backend en cada petición.
 */
export function proxy(request: NextRequest) {
  const tieneSesion = COOKIES_DE_SESION.some((nombre) => request.cookies.has(nombre));
  if (tieneSesion) return NextResponse.next();

  const login = new URL("/login", request.url);
  login.searchParams.set("siguiente", `${request.nextUrl.pathname}${request.nextUrl.search}`);
  return NextResponse.redirect(login);
}

export const config = {
  matcher: ["/perfil/:path*", "/checkout/:path*", "/panel", "/panel/:path*"],
};
