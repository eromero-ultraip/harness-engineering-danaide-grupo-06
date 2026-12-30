import Link from "next/link";
import type { ReactNode } from "react";
import { salir } from "@/app/acciones";

export default function LayoutSesion({ children }: { children: ReactNode }) {
  return (
    <>
      <header className="barra">
        <nav>
          <strong>Mesa de Ayuda</strong>
          <Link href="/tickets">Tickets</Link>
          <Link href="/tickets/nuevo">Nuevo ticket</Link>
          <form action={salir}>
            <button className="secundario">Salir</button>
          </form>
        </nav>
      </header>
      <main>{children}</main>
    </>
  );
}
