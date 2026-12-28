"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { conSesion, pedirSesion, rechazoDeAcceso } from "@/lib/api";
import { mensaje } from "@/lib/mensajes";
import { borrarToken, guardarToken } from "@/lib/sesion";
import type { Ticket } from "@/lib/tickets";

/** El motivo del último rechazo, para mostrar en el formulario. */
export type Estado = { error?: string };

const texto = (datos: FormData, campo: string) => String(datos.get(campo) ?? "");

export async function ingresar(_previo: Estado, datos: FormData): Promise<Estado> {
  const sesion = await pedirSesion(texto(datos, "usuario"), texto(datos, "contrasena"));
  if (!sesion.ok) {
    return { error: mensaje(sesion.codigo) };
  }
  const { token } = sesion.datos;
  const rechazo = await rechazoDeAcceso(token);
  if (rechazo) {
    return { error: mensaje(rechazo.codigo) };
  }
  await guardarToken(token);
  redirect("/tickets");
}

export async function salir(): Promise<void> {
  await borrarToken();
  redirect("/ingreso");
}

export async function crear(_previo: Estado, datos: FormData): Promise<Estado> {
  const cuerpo: Record<string, string> = {
    titulo: texto(datos, "titulo"),
    cliente: texto(datos, "cliente"),
    descripcion: texto(datos, "descripcion"),
  };
  // Un selector sin elegir no se manda: la API responde que falta, no que es inválido.
  for (const campo of ["prioridad", "categoria"]) {
    const valor = texto(datos, campo);
    if (valor) {
      cuerpo[campo] = valor;
    }
  }
  const respuesta = await conSesion<Ticket>("/tickets", { metodo: "POST", cuerpo });
  if (!respuesta.ok) {
    return { error: mensaje(respuesta.codigo) };
  }
  redirect(`/tickets/${respuesta.datos.id}`);
}

export async function escalar(id: number): Promise<Estado> {
  const respuesta = await conSesion<Ticket>(`/tickets/${id}/escalamientos`, { metodo: "POST" });
  // También si se rechazó: puede que otro agente haya cambiado el ticket.
  revalidatePath(`/tickets/${id}`);
  return respuesta.ok ? {} : { error: mensaje(respuesta.codigo) };
}
