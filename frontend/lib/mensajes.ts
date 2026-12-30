export const GENERICO = "No se pudo completar la operación. Probá de nuevo en un momento.";

const TEXTOS = new Map([
  ["usuario_obligatorio", "Ingresá el usuario."],
  ["contrasena_obligatoria", "Ingresá la contraseña."],
  ["credenciales_invalidas", "El usuario o la contraseña no son válidos."],
  ["token_invalido", "La sesión no es válida o venció. Volvé a ingresar."],
  ["rol_no_autorizado", "Tu rol no tiene acceso a los tickets."],
  ["titulo_obligatorio", "Ingresá el título."],
  ["titulo_invalido", "El título tiene que ser un texto."],
  ["cliente_obligatorio", "Ingresá el cliente."],
  ["cliente_invalido", "El cliente tiene que ser un texto."],
  ["descripcion_obligatoria", "Ingresá la descripción."],
  ["descripcion_invalida", "La descripción tiene que ser un texto."],
  ["prioridad_obligatoria", "Elegí la prioridad."],
  ["prioridad_invalida", "La prioridad no es una de las opciones."],
  ["categoria_obligatoria", "Elegí la categoría."],
  ["categoria_invalida", "La categoría no es una de las opciones."],
  ["campo_no_permitido", "El pedido trae un dato que no corresponde."],
  ["filtro_vacio", "El filtro de cliente o de título está en blanco."],
  ["identificador_invalido", "El identificador del ticket no es válido."],
  ["identificador_inexistente", "El ticket no existe."],
  ["nivel_maximo", "El ticket ya estaba en el nivel máximo."],
]);

export function mensaje(codigo: string | undefined): string {
  return TEXTOS.get(codigo ?? "") ?? GENERICO;
}
