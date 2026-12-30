// MDA-9
import { expect, test } from "@playwright/test";
import { api, dato, fecha, historial, ingresarComoAgente } from "./ayuda";

test("r11: desde el listado muestra los once campos y avisa que nunca se escaló", async ({ page, request }) => {
  const ticket = await (await api(request)).crear({ descripcion: "Primera línea\nsegunda línea" });
  await ingresarComoAgente(page);
  await page.getByRole("link", { name: ticket.titulo }).click();

  await expect(page).toHaveURL(new RegExp(`/tickets/${ticket.id}$`));
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(`#${ticket.id} ${ticket.titulo}`);
  for (const [etiqueta, valor] of [
    ["Cliente", ticket.cliente],
    ["Prioridad", ticket.prioridad],
    ["Categoría", ticket.categoria],
    ["Estado", "abierto"],
    ["Nivel", "1"],
    ["Creado", fecha(ticket.creado)],
    ["Vence primera respuesta", fecha(ticket.vence_primera_respuesta)],
    ["Vence resolución", fecha(ticket.vence_resolucion)],
  ]) {
    await expect(dato(page, etiqueta), etiqueta).toHaveText(valor);
  }
  expect(await dato(page, "Descripción").innerText()).toBe(ticket.descripcion);
  await expect(page.getByText("Este ticket nunca se escaló.")).toBeVisible();
  await expect(historial(page)).toHaveCount(0);
});

test("r11: muestra el historial con nivel, momento y agente", async ({ page, request }) => {
  const datos = await api(request);
  const ticket = await datos.crear();
  await datos.escalar(ticket.id);
  await datos.escalar(ticket.id);
  await ingresarComoAgente(page);
  await page.goto(`/tickets/${ticket.id}`);

  await expect(historial(page)).toHaveCount(2);
  const momentos = await datos.momentos(ticket.id);
  for (const [i, nivel] of ["2", "3"].entries()) {
    await expect(historial(page).nth(i).getByRole("cell")).toHaveText([
      nivel,
      fecha(momentos[i]),
      "agente",
    ]);
  }
  await expect(page.getByText("Este ticket nunca se escaló.")).toHaveCount(0);
});

test("r12: avisa que no se encontró un ticket inexistente o mal formado", async ({ page }) => {
  await ingresarComoAgente(page);
  for (const id of ["999999999", "abc", "0", "1.5", "-1"]) {
    await page.goto(`/tickets/${id}`);
    await expect(page.getByRole("heading", { name: "No se encontró el ticket" }), id).toBeVisible();
  }
});
