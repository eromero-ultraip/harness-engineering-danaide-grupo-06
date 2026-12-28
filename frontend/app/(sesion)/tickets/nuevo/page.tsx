import { crear } from "@/app/acciones";
import { Formulario } from "@/componentes/Formulario";
import { Selector } from "@/componentes/Selector";
import { exigirSesion } from "@/lib/api";
import { CATEGORIAS, PRIORIDADES } from "@/lib/tickets";

export default async function Alta() {
  await exigirSesion();
  return (
    <>
      <h1>Nuevo ticket</h1>
      <Formulario accion={crear} boton="Crear ticket">
        <label>
          Título
          <input name="titulo" />
        </label>
        <label>
          Cliente
          <input name="cliente" />
        </label>
        <label>
          Descripción
          <textarea name="descripcion" rows={5} />
        </label>
        <Selector etiqueta="Prioridad" nombre="prioridad" opciones={PRIORIDADES} vacia="Elegir…" />
        <Selector etiqueta="Categoría" nombre="categoria" opciones={CATEGORIAS} vacia="Elegir…" />
      </Formulario>
    </>
  );
}
