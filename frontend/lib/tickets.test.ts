// MDA-9
import { readFileSync } from "node:fs";
import { expect, test } from "vitest";
import { CATEGORIAS, NIVEL_MAXIMO, PRIORIDADES } from "./tickets";

const leer = (archivo: string) =>
  readFileSync(new URL(`../../app/${archivo}`, import.meta.url), "utf8");

const lista = (nombre: string) => {
  const [, valores] = new RegExp(`^${nombre} = \\((.*)\\)`, "m").exec(leer("errores.py"))!;
  return [...valores.matchAll(/"(\w+)"/g)].map((m) => m[1]);
};

test("las opciones y el nivel máximo son los de la API", () => {
  expect(PRIORIDADES).toEqual(lista("PRIORIDADES"));
  expect(CATEGORIAS).toEqual(lista("CATEGORIAS"));
  expect(leer("main.py")).toMatch(new RegExp(`^NIVEL_MAXIMO = ${NIVEL_MAXIMO}$`, "m"));
});
