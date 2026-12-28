"use server";

import { redirect } from "next/navigation";
import { pedirSesion, rechazoDeAcceso } from "@/lib/api";
import { mensaje } from "@/lib/mensajes";
import { borrarToken, guardarToken } from "@/lib/sesion";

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
    return { error: mensaje(rechazo) };
  }
  await guardarToken(token);
  redirect("/tickets");
}

export async function salir(): Promise<void> {
  await borrarToken();
  redirect("/ingreso");
}
