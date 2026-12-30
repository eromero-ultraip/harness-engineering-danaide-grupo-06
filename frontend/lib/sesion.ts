import "server-only";
import { cookies } from "next/headers";

const COOKIE = "sesion";

export async function leerToken(): Promise<string | undefined> {
  return (await cookies()).get(COOKIE)?.value;
}

/** Sin vencimiento propio: cuándo vence la sesión lo decide la API con un 401. */
export async function guardarToken(token: string): Promise<void> {
  (await cookies()).set(COOKIE, token, {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.COOKIE_SEGURA === "1",
    path: "/",
  });
}

export async function borrarToken(): Promise<void> {
  (await cookies()).delete(COOKIE);
}
