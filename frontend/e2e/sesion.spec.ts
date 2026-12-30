// MDA-9
import { expect, test } from "@playwright/test";
import { ingresar, ingresarComoAgente, firmarToken } from "./ayuda";

test("r1: un agente ingresa y ve el listado", async ({ page }) => {
  await ingresar(page);
  await expect(page).toHaveURL(/\/tickets$/);
  await expect(page.getByRole("heading", { name: "Tickets", exact: true })).toBeVisible();
});

for (const [caso, usuario, contrasena] of [
  ["la contraseña no coincide", "agente", "otra"],
  ["el usuario no existe", "nadie", "agente-sintetico"],
]) {
  test(`r2: avisa que las credenciales no son válidas si ${caso}`, async ({ page }) => {
    await ingresar(page, usuario, contrasena);
    await expect(page.getByRole("main").getByRole("alert")).toHaveText(
      "El usuario o la contraseña no son válidos.",
    );
    await expect(page).toHaveURL(/\/ingreso$/);
  });
}

test("r3: operaciones ve que su rol no tiene acceso y no queda con sesión", async ({ page, context }) => {
  await ingresar(page, "operaciones");
  await expect(page.getByRole("main").getByRole("alert")).toHaveText(
    "Tu rol no tiene acceso a los tickets.",
  );
  await expect(page).toHaveURL(/\/ingreso$/);
  expect(await context.cookies()).toEqual([]);
  await page.goto("/tickets");
  await expect(page).toHaveURL(/\/ingreso$/);
});

test("r5: el token no queda al alcance del JavaScript de la página", async ({ page, context }) => {
  const cuerpos: Promise<string>[] = [];
  page.on("response", (r) => cuerpos.push(r.text().catch(() => "")));
  await ingresarComoAgente(page);
  const cookies = await context.cookies();
  expect(cookies).toHaveLength(1);
  expect(cookies[0].httpOnly).toBe(true);
  const token = cookies[0].value;
  expect(token.split(".")).toHaveLength(3);

  await page.reload();
  const visible = await page.evaluate(() =>
    [
      document.cookie,
      JSON.stringify(localStorage),
      JSON.stringify(sessionStorage),
      document.documentElement.outerHTML,
    ].join("\n"),
  );
  expect(visible).not.toContain(token);
  expect((await Promise.all(cuerpos)).join("\n")).not.toContain(token);
});

const RUTAS = ["/tickets", "/tickets/nuevo", "/tickets/1"];
const SESIONES: [string, () => string | null][] = [
  ["sin sesión", () => null],
  ["con un token inválido", () => "no-es-un-token"],
  ["con un token vencido", () => firmarToken(-3600)],
];
test("r4: el token de prueba solo se rechaza por estar vencido", async ({ page, context, baseURL }) => {
  await context.addCookies([{ name: "sesion", value: firmarToken(3600), url: baseURL! }]);
  await page.goto("/tickets");
  await expect(page).toHaveURL(/\/tickets$/);
});

for (const [caso, token] of SESIONES) {
  test(`r4: ${caso} lleva al ingreso`, async ({ page, context, baseURL }) => {
    const valor = token();
    if (valor) {
      await context.addCookies([{ name: "sesion", value: valor, url: baseURL! }]);
    }
    for (const ruta of RUTAS) {
      await page.goto(ruta);
      await expect(page, ruta).toHaveURL(/\/ingreso$/);
      await expect(page.getByRole("button", { name: "Ingresar" })).toBeVisible();
    }
  });
}

test("r6: al salir vuelve al ingreso y la sesión ya no se acepta", async ({ page, context }) => {
  await ingresarComoAgente(page);
  await page.getByRole("button", { name: "Salir" }).click();
  await expect(page).toHaveURL(/\/ingreso$/);
  expect(await context.cookies()).toEqual([]);
  await page.goto("/tickets");
  await expect(page).toHaveURL(/\/ingreso$/);
});
