import type { Metadata } from "next";
import { Playfair_Display, Plus_Jakarta_Sans } from "next/font/google";

import { AuthProvider } from "@/components/auth/AuthProvider";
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

export const metadata: Metadata = {
  title: "Belenes Joshua",
  description: "Pesebres tallados a mano y decoración navideña artesanal.",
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
            <Header />
            <main id="contenido" tabIndex={-1} className="flex-1">
              {children}
            </main>
            <Footer />
          </AuthProvider>
        </ToastProvider>
      </body>
    </html>
  );
}
