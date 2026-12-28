// MDA-9
import { readFileSync } from "node:fs";
import { expect, test } from "vitest";
import { GENERICO, mensaje } from "./mensajes";

const leer = (archivo: string) =>
  readFileSync(new URL(`../../app/${archivo}`, import.meta.url), "utf8");

const codigos = new Set([
  ...[...leer("main.py").matchAll(/detail="(\w+)"/g)].map((m) => m[1]),
  ...[...leer("errores.py").matchAll(/"(\w+_(?:obligatori[oa]|invalid[oa]|permitido))"/g)].map(
    (m) => m[1],
  ),
]);

test("cada código que declara la API tiene su texto", () => {
  expect(codigos.size).toBeGreaterThan(15);
  for (const codigo of codigos) {
    expect(mensaje(codigo), codigo).not.toBe(GENERICO);
    expect(mensaje(codigo), codigo).not.toContain("_");
  }
});

test("un código desconocido o ausente da el texto genérico", () => {
  expect(mensaje("otra_cosa")).toBe(GENERICO);
  expect(mensaje("toString")).toBe(GENERICO);
  expect(mensaje(undefined)).toBe(GENERICO);
});
