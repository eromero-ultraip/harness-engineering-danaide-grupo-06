"use client";

import { startTransition, useActionState, type ReactNode } from "react";
import type { Estado } from "@/app/acciones";

type Props = {
  accion: (previo: Estado, datos: FormData) => Promise<Estado>;
  /** Sin texto no hay botón, pero el último rechazo se sigue viendo. */
  boton?: string;
  children?: ReactNode;
};

export function Formulario({ accion, boton, children }: Props) {
  const [estado, enviar, enviando] = useActionState(accion, {});
  return (
    <form
      className="datos"
      action={enviar}
      onSubmit={(evento) => {
        // React vacía el formulario al terminar una acción: así se conserva lo escrito.
        evento.preventDefault();
        const datos = new FormData(evento.currentTarget);
        startTransition(() => enviar(datos));
      }}
    >
      {children}
      {estado.error && (
        <p role="alert" className="aviso error">
          {estado.error}
        </p>
      )}
      {boton && <button disabled={enviando}>{boton}</button>}
    </form>
  );
}
