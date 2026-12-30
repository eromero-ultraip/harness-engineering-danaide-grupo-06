// MDA-9
import { expect, test } from "vitest";
import { fechaUtc } from "./fechas";

test("muestra la fecha de la API en UTC y lo indica", () => {
  expect(fechaUtc("2026-12-18T14:05:09Z")).toBe("18/12/2026 14:05:09 UTC");
});
