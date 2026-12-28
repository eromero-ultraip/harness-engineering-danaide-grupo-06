// MDA-9
import { expect, test, type Page } from "@playwright/test";
import { api, fecha, ingresarComoAgente, unico } from "./ayuda";

const fila = (page: Page, titulo: string) => page.getByRole("row").filter({ hasText: titulo });
const filas = (page: Page) => page.locator("tbody").getByRole("row");

test("r7: muestra cada ticket con sus datos y vencimientos, en el orden de la API", async ({ page, request }) => {
  const datos = await api(request);
  const marca = unico("Orden");
  const primero = await datos.crear({ titulo: `${marca} a`, prioridad: "urgente", categoria: "acceso" });
  const segundo = await datos.crear({ titulo: `${marca} b`, prioridad: "baja", categoria: "hardware" });
  await datos.escalar(segundo.id);

  await ingresarComoAgente(page);
  for (const [ticket, nivel] of [[primero, 1], [segundo, 2]] as const) {
    await expect(fila(page, ticket.titulo).getByRole("cell")).toHaveText([
      String(ticket.id),
      ticket.titulo,
      ticket.cliente,
      ticket.prioridad,
      ticket.categoria,
      "abierto",
      String(nivel),
      fecha(ticket.vence_primera_respuesta),
      fecha(ticket.vence_resolucion),
    ]);
  }
  const ids = (await filas(page).locator("td:first-child").allTextContents()).map(Number);
  expect(ids.indexOf(primero.id)).toBeGreaterThanOrEqual(0);
  expect(ids).toEqual([...ids].sort((a, b) => a - b));
  await expect(page.getByRole("columnheader")).toHaveText([
    "Id",
    "Título",
    "Cliente",
    "Prioridad",
    "Categoría",
    "Estado",
    "Nivel",
    "Vence primera respuesta",
    "Vence resolución",
  ]);
});

test("r8: cada filtro deja solo los tickets que coinciden, y juntos se cumplen todos", async ({ page, request }) => {
  const datos = await api(request);
  const cliente = unico("Cliente");
  const base = { cliente, prioridad: "alta", categoria: "software" };
  const buscado = await datos.crear({ ...base, titulo: "Impresora trabada" });
  const otraPrioridad = await datos.crear({ ...base, titulo: "Impresora lenta", prioridad: "baja" });
  const otraCategoria = await datos.crear({ ...base, titulo: "Impresora rota", categoria: "hardware" });
  const otroTitulo = await datos.crear({ ...base, titulo: "Monitor apagado" });
  const ids = (...tickets: { id: number }[]) => tickets.map((t) => String(t.id));
  const primeraColumna = filas(page).locator("td:first-child");
  const filtrar = () => page.getByRole("button", { name: "Filtrar" }).click();

  await ingresarComoAgente(page);
  await page.getByLabel("Cliente").fill(cliente);
  await filtrar();
  await expect(primeraColumna).toHaveText(ids(buscado, otraPrioridad, otraCategoria, otroTitulo));

  await page.getByLabel("Prioridad").selectOption("alta");
  await filtrar();
  await expect(primeraColumna).toHaveText(ids(buscado, otraCategoria, otroTitulo));

  await page.getByLabel("Categoría").selectOption("software");
  await filtrar();
  await expect(primeraColumna).toHaveText(ids(buscado, otroTitulo));

  await page.getByLabel("Título").fill("impresora");
  await filtrar();
  await expect(primeraColumna).toHaveText(ids(buscado));
  await expect(page.getByLabel("Cliente")).toHaveValue(cliente);
  await expect(page.getByLabel("Prioridad")).toHaveValue("alta");
});

test("r8: avisa cuando no hay coincidencias", async ({ page }) => {
  await ingresarComoAgente(page);
  await page.getByLabel("Título").fill(unico("no existe"));
  await page.getByRole("button", { name: "Filtrar" }).click();
  await expect(page.getByText("No hay tickets que coincidan con los filtros.")).toBeVisible();
  await expect(page.getByRole("table")).toHaveCount(0);
});

test("r8: muestra el rechazo de la API a un filtro en blanco", async ({ page }) => {
  await ingresarComoAgente(page);
  await page.getByLabel("Título").fill("   ");
  await page.getByRole("button", { name: "Filtrar" }).click();
  await expect(page.getByRole("main").getByRole("alert")).toHaveText(
    "El filtro de cliente o de título está en blanco.",
  );
});

test("r8: volver a Tickets limpia los filtros elegidos", async ({ page }) => {
  await ingresarComoAgente(page);
  await page.getByLabel("Prioridad").selectOption("alta");
  await page.getByLabel("Cliente").fill("Cliente");
  await page.getByRole("button", { name: "Filtrar" }).click();
  await expect(page).toHaveURL(/prioridad=alta/);
  await page.getByRole("link", { name: "Tickets", exact: true }).click();
  await expect(page).toHaveURL(/\/tickets$/);
  await expect(page.getByLabel("Prioridad")).toHaveValue("");
  await expect(page.getByLabel("Cliente")).toHaveValue("");
});
