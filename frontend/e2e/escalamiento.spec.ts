// MDA-9
import { expect, test } from "@playwright/test";
import { api, dato, historial, ingresarComoAgente } from "./ayuda";

const MAXIMO = "El ticket está en el nivel máximo.";

test("r13: escalar muestra el nivel y la entrada nueva sin recargar", async ({ page, request }) => {
  const ticket = await (await api(request)).crear();
  await ingresarComoAgente(page);
  await page.goto(`/tickets/${ticket.id}`);
  await page.evaluate(() => Object.assign(window, { sinRecargar: true }));

  for (const [entradas, nivel] of [[1, "2"], [2, "3"]] as const) {
    await page.getByRole("button", { name: "Escalar" }).click();
    await expect(dato(page, "Nivel")).toHaveText(nivel);
    await expect(historial(page)).toHaveCount(entradas);
    await expect(historial(page).last().getByRole("cell").first()).toHaveText(nivel);
  }
  expect(await page.evaluate(() => "sinRecargar" in window)).toBe(true);
});

test("r14: en nivel 3 indica el máximo y no ofrece escalar", async ({ page, request }) => {
  const datos = await api(request);
  const ticket = await datos.crear();
  await ingresarComoAgente(page);
  await page.goto(`/tickets/${ticket.id}`);
  await expect(page.getByRole("button", { name: "Escalar" })).toBeVisible();
  await expect(page.getByText(MAXIMO)).toHaveCount(0);

  await datos.escalar(ticket.id);
  await datos.escalar(ticket.id);
  await page.reload();
  await expect(page.getByText(MAXIMO)).toBeVisible();
  await expect(page.getByRole("button", { name: "Escalar" })).toHaveCount(0);
});

test("r15: si otro lo llevó a nivel 3, muestra el motivo y el detalle actualizado", async ({ page, request }) => {
  const datos = await api(request);
  const ticket = await datos.crear();
  await ingresarComoAgente(page);
  await page.goto(`/tickets/${ticket.id}`);
  await datos.escalar(ticket.id);
  await datos.escalar(ticket.id);
  await page.getByRole("button", { name: "Escalar" }).click();

  await expect(page.getByRole("main").getByRole("alert")).toHaveText(
    "El ticket ya estaba en el nivel máximo.",
  );
  await expect(dato(page, "Nivel")).toHaveText("3");
  await expect(historial(page)).toHaveCount(2);
  await expect(page.getByRole("button", { name: "Escalar" })).toHaveCount(0);
});
