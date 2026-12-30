// MDA-9
import { expect, test } from "@playwright/test";
import { ingresarComoAgente, unico } from "./ayuda";

test("r9: un alta válida lleva al detalle del ticket creado", async ({ page }) => {
  const titulo = unico("Sin acceso");
  await ingresarComoAgente(page);
  await page.getByRole("link", { name: "Nuevo ticket" }).click();
  // El listado también tiene campos Título y Cliente: esperar a que cambie la página.
  await expect(page.getByRole("heading", { name: "Nuevo ticket" })).toBeVisible();
  await page.getByLabel("Título").fill(titulo);
  await page.getByLabel("Cliente").fill("Cliente Norte");
  await page.getByLabel("Descripción").fill("No puede entrar al correo");
  await page.getByLabel("Prioridad").selectOption("urgente");
  await page.getByLabel("Categoría").selectOption("acceso");
  await page.getByRole("button", { name: "Crear ticket" }).click();

  await expect(page).toHaveURL(/\/tickets\/\d+$/);
  await expect(page.getByRole("heading", { level: 1 })).toContainText(titulo);
  for (const texto of ["Cliente Norte", "No puede entrar al correo", "urgente", "acceso"]) {
    await expect(page.getByRole("definition").filter({ hasText: texto })).toBeVisible();
  }
});

test("r10: un alta rechazada muestra el motivo y conserva lo escrito", async ({ page }) => {
  await ingresarComoAgente(page);
  await page.goto("/tickets/nuevo");
  await page.getByLabel("Título").fill("   ");
  await page.getByLabel("Cliente").fill("Cliente Norte");
  await page.getByLabel("Descripción").fill("Sin enlace\ndesde ayer");
  await page.getByLabel("Prioridad").selectOption("media");
  await page.getByLabel("Categoría").selectOption("conectividad");
  await page.getByRole("button", { name: "Crear ticket" }).click();

  await expect(page.locator("form").getByRole("alert")).toHaveText("Ingresá el título.");
  await expect(page).toHaveURL(/\/tickets\/nuevo$/);
  await expect(page.getByLabel("Título")).toHaveValue("   ");
  await expect(page.getByLabel("Cliente")).toHaveValue("Cliente Norte");
  await expect(page.getByLabel("Descripción")).toHaveValue("Sin enlace\ndesde ayer");
  await expect(page.getByLabel("Prioridad")).toHaveValue("media");
  await expect(page.getByLabel("Categoría")).toHaveValue("conectividad");
});

test("r10: pide la prioridad si no se eligió", async ({ page }) => {
  await ingresarComoAgente(page);
  await page.goto("/tickets/nuevo");
  await page.getByLabel("Título").fill("Corte");
  await page.getByLabel("Cliente").fill("Cliente Norte");
  await page.getByLabel("Descripción").fill("Sin enlace");
  await page.getByRole("button", { name: "Crear ticket" }).click();
  await expect(page.locator("form").getByRole("alert")).toHaveText("Elegí la prioridad.");
});

test("un error de la API al crear conserva lo escrito", async ({ page }) => {
  await ingresarComoAgente(page);
  await page.goto("/tickets/nuevo");
  // PostgreSQL no guarda el carácter nulo: es la forma de provocar un 500 sin apagar la API.
  await page.getByLabel("Título").fill("Corte\0");
  await page.getByLabel("Cliente").fill("Cliente Norte");
  await page.getByLabel("Descripción").fill("Sin enlace");
  await page.getByLabel("Prioridad").selectOption("media");
  await page.getByLabel("Categoría").selectOption("acceso");
  await page.getByRole("button", { name: "Crear ticket" }).click();
  await expect(page.locator("form").getByRole("alert")).toHaveText(
    "No se pudo completar la operación. Probá de nuevo en un momento.",
  );
  await expect(page.getByLabel("Descripción")).toHaveValue("Sin enlace");
});
