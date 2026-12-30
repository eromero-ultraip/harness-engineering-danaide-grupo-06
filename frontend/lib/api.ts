import "server-only";
import { redirect } from "next/navigation";
import { leerToken } from "./sesion";

const API_URL = process.env.API_URL ?? "http://localhost:8000";

export type Rechazo = { ok: false; estado: number; codigo?: string };
export type Respuesta<T> = { ok: true; datos: T } | Rechazo;

type Pedido = { metodo?: "GET" | "POST"; cuerpo?: object };

async function pedir<T>(ruta: string, token?: string, pedido: Pedido = {}): Promise<Respuesta<T>> {
  // La ruta sin los filtros: pueden traer el nombre de quien reporta y no va a los logs.
  const operacion = `${pedido.metodo ?? "GET"} ${ruta.split("?")[0]}`;
  let respuesta: Response;
  try {
    respuesta = await fetch(API_URL + ruta, {
      method: pedido.metodo ?? "GET",
      cache: "no-store",
      headers: {
        ...(token && { Authorization: `Bearer ${token}` }),
        ...(pedido.cuerpo && { "Content-Type": "application/json" }),
      },
      body: pedido.cuerpo && JSON.stringify(pedido.cuerpo),
    });
  } catch {
    console.error(`La API no responde: ${operacion}`);
    return { ok: false, estado: 503 };
  }
  if (respuesta.ok) {
    return { ok: true, datos: await respuesta.json() };
  }
  if (respuesta.status >= 500) {
    console.error(`La API respondió ${respuesta.status}: ${operacion}`);
    return { ok: false, estado: respuesta.status };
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
 * la API mira token y rol antes que el identificador: 422 es que pasó, cualquier otra cosa es un rechazo.
 */
export async function rechazoDeAcceso(token: string): Promise<Rechazo | undefined> {
  const respuesta = await pedir("/tickets/0", token);
  return respuesta.ok || respuesta.estado === 422 ? undefined : respuesta;
}

const sinAcceso = (respuesta: Rechazo) => [401, 403].includes(respuesta.estado);

/** Corta y lleva al ingreso si no hay una sesión vigente con acceso a los tickets. */
export async function exigirSesion(): Promise<void> {
  const token = await leerToken();
  const rechazo = token ? await rechazoDeAcceso(token) : undefined;
  if (!token || (rechazo && sinAcceso(rechazo))) {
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
  if (!respuesta.ok && sinAcceso(respuesta)) {
    redirect("/ingreso");
  }
  return respuesta;
}
