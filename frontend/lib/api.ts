import "server-only";
import { redirect } from "next/navigation";
import { leerToken } from "./sesion";

const API_URL = process.env.API_URL ?? "http://localhost:8000";

export type Respuesta<T> = { ok: true; datos: T } | { ok: false; estado: number; codigo?: string };

type Pedido = { metodo?: "GET" | "POST"; cuerpo?: object };

async function pedir<T>(ruta: string, token?: string, pedido: Pedido = {}): Promise<Respuesta<T>> {
  const respuesta = await fetch(API_URL + ruta, {
    method: pedido.metodo ?? "GET",
    cache: "no-store",
    headers: {
      ...(token && { Authorization: `Bearer ${token}` }),
      ...(pedido.cuerpo && { "Content-Type": "application/json" }),
    },
    body: pedido.cuerpo && JSON.stringify(pedido.cuerpo),
  });
  if (respuesta.ok) {
    return { ok: true, datos: await respuesta.json() };
  }
  if (respuesta.status >= 500) {
    throw new Error(`La API respondió ${respuesta.status} en ${ruta}`);
  }
  const { detail } = await respuesta.json();
  return {
    ok: false,
    estado: respuesta.status,
    codigo: typeof detail === "string" ? detail : undefined,
  };
}

export function pedirSesion(usuario: string, contrasena: string) {
  return pedir<{ token: string }>("/sesion", undefined, {
    metodo: "POST",
    cuerpo: { usuario, contrasena },
  });
}

/**
 * Pregunta a la API si el token puede trabajar con tickets. El 0 nunca es un identificador válido y
 * la API mira token y rol antes que el identificador: 401 o 403 es un rechazo, 422 es que pasó.
 */
export async function rechazoDeAcceso(token: string): Promise<string | undefined> {
  const respuesta = await pedir("/tickets/0", token);
  return !respuesta.ok && [401, 403].includes(respuesta.estado) ? respuesta.codigo : undefined;
}

/** Corta y lleva al ingreso si no hay una sesión vigente con acceso a los tickets. */
export async function exigirSesion(): Promise<void> {
  const token = await leerToken();
  if (!token || (await rechazoDeAcceso(token))) {
    redirect("/ingreso");
  }
}

/** Pedido con la sesión del navegador. Sin sesión vigente, lleva al ingreso. */
export async function conSesion<T>(ruta: string, pedido?: Pedido): Promise<Respuesta<T>> {
  const token = await leerToken();
  if (!token) {
    redirect("/ingreso");
  }
  const respuesta = await pedir<T>(ruta, token, pedido);
  if (!respuesta.ok && [401, 403].includes(respuesta.estado)) {
    redirect("/ingreso");
  }
  return respuesta;
}
