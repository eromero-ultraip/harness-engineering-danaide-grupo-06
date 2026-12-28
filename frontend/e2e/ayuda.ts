// MDA-9
import { createHmac, randomUUID } from "node:crypto";
import { expect, type APIRequestContext, type Page } from "@playwright/test";
import type { Ticket } from "../lib/tickets";

const API = process.env.API_URL ?? "http://localhost:8000";
const SECRETO = process.env.TOKEN_SECRETO ?? "mesa-ayuda-secreto-sintetico";

export async function ingresar(page: Page, usuario = "agente", contrasena = `${usuario}-sintetico`) {
  await page.goto("/ingreso");
  await page.getByLabel("Usuario").fill(usuario);
  await page.getByLabel("Contraseña").fill(contrasena);
  await page.getByRole("button", { name: "Ingresar" }).click();
}

export async function ingresarComoAgente(page: Page) {
  await ingresar(page);
  await expect(page.getByRole("heading", { name: "Tickets", exact: true })).toBeVisible();
}

/** Prepara datos directo en la API, sin pasar por el front. */
export async function api(request: APIRequestContext) {
  const sesion = await request.post(`${API}/sesion`, {
    data: { usuario: "agente", contrasena: "agente-sintetico" },
  });
  const headers = { Authorization: `Bearer ${(await sesion.json()).token}` };
  return {
    async crear(cambios: Partial<Ticket> = {}): Promise<Ticket> {
      const respuesta = await request.post(`${API}/tickets`, {
        headers,
        data: {
          titulo: unico("Corte de red"),
          cliente: "Cliente Sintetico",
          descripcion: "Sin enlace",
          prioridad: "alta",
          categoria: "software",
          ...cambios,
        },
      });
      expect(respuesta.status()).toBe(201);
      return respuesta.json();
    },
    async momentos(id: number): Promise<string[]> {
      const respuesta = await request.get(`${API}/tickets/${id}/escalamientos`, { headers });
      return (await respuesta.json()).map((entrada: { momento: string }) => entrada.momento);
    },
    async escalar(id: number) {
      const respuesta = await request.post(`${API}/tickets/${id}/escalamientos`, { headers });
      expect(respuesta.status()).toBe(200);
    },
  };
}

export const unico = (texto: string) => `${texto} ${randomUUID().slice(0, 8)}`;

export const fecha = (texto: string) => {
  const [, a, m, d, hora] = /^(\d+)-(\d+)-(\d+)T(.*)Z$/.exec(texto)!;
  return `${d}/${m}/${a} ${hora} UTC`;
};

/** Token de agente firmado como lo hace la API, que vence dentro de esos segundos. */
export function firmarToken(segundos: number): string {
  const parte = (dato: object) => Buffer.from(JSON.stringify(dato)).toString("base64url");
  const ahora = Math.floor(Date.now() / 1000);
  const cuerpo = `${parte({ alg: "HS256", typ: "JWT" })}.${parte({
    sub: "agente",
    rol: "agente",
    iat: ahora - 7200,
    exp: ahora + segundos,
  })}`;
  return `${cuerpo}.${createHmac("sha256", SECRETO).update(cuerpo).digest("base64url")}`;
}

/** El valor que el detalle muestra al lado de una etiqueta. */
export const dato = (page: Page, etiqueta: string) =>
  page
    .locator("dl > div")
    .filter({ has: page.getByRole("term").getByText(etiqueta, { exact: true }) })
    .getByRole("definition");

export const historial = (page: Page) => page.locator("tbody").getByRole("row");
