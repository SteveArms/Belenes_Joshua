import type { Metadata } from "next";
import { Playfair_Display, Plus_Jakarta_Sans } from "next/font/google";

import { AuthProvider } from "@/components/auth/AuthProvider";
import { CarritoProvider } from "@/components/carrito/CarritoProvider";
import { Footer } from "@/components/layout/Footer";
import { Header } from "@/components/layout/Header";
import { ToastProvider } from "@/components/ui/Toast";

import "./globals.css";

// Títulos: serif de alto contraste, como en el diseño de Stitch.
const playfair = Playfair_Display({
  variable: "--font-playfair",
  subsets: ["latin"],
});

// Cuerpo, menú y botones.
const jakarta = Plus_Jakarta_Sans({
  variable: "--font-jakarta",
  subsets: ["latin"],
});

const DESCRIPCION = "Pesebres tallados a mano y decoración navideña artesanal.";

export const metadata: Metadata = {
  // Base para las URL absolutas de Open Graph y canonical.
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000"),
  title: { default: "Belenes Joshua", template: "%s | Belenes Joshua" },
  description: DESCRIPCION,
  applicationName: "Belenes Joshua",
  openGraph: {
    siteName: "Belenes Joshua",
    title: "Belenes Joshua",
    description: DESCRIPCION,
    locale: "es_PE",
    type: "website",
    images: [{ url: "/logo.png", alt: "Logo de Belenes Joshua" }],
  },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="es" className={`${playfair.variable} ${jakarta.variable} h-full scroll-pt-16 antialiased lg:scroll-pt-20`}>
      <body className="flex min-h-full flex-col bg-crema font-sans text-tinta">
        <a
          href="#contenido"
          className="sr-only rounded-sm bg-blanco px-4 py-2 font-semibold text-marino-oscuro focus:not-sr-only focus:absolute focus:start-4 focus:top-4 focus:z-50"
        >
          Saltar al contenido
        </a>
        <ToastProvider>
          <AuthProvider>
            <CarritoProvider>
              <Header />
              <main id="contenido" tabIndex={-1} className="flex-1">
                {children}
              </main>
              <Footer />
            </CarritoProvider>
          </AuthProvider>
        </ToastProvider>
      </body>
    </html>
  );
}
