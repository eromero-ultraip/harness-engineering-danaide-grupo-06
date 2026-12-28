import Link from "next/link";
import { Selector } from "@/componentes/Selector";
import { conSesion } from "@/lib/api";
import { fechaUtc } from "@/lib/fechas";
import { mensaje } from "@/lib/mensajes";
import { CATEGORIAS, PRIORIDADES, type Ticket } from "@/lib/tickets";

const FILTROS = ["prioridad", "categoria", "cliente", "titulo"];

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

export default async function Listado({ searchParams }: Props) {
  const parametros = await searchParams;
  const filtros: Record<string, string> = {};
  for (const nombre of FILTROS) {
    const valor = [parametros[nombre]].flat()[0];
    if (valor) {
      filtros[nombre] = valor;
    }
  }
  const respuesta = await conSesion<Ticket[]>(`/tickets?${new URLSearchParams(filtros)}`);

  return (
    <>
      <h1>Tickets</h1>
      {/* La clave rearma los campos cuando cambian los filtros de la URL. */}
      <form key={JSON.stringify(filtros)} className="filtros" action="/tickets">
        <Selector
          etiqueta="Prioridad"
          nombre="prioridad"
          opciones={PRIORIDADES}
          vacia="Todas"
          valor={filtros.prioridad}
        />
        <Selector
          etiqueta="Categoría"
          nombre="categoria"
          opciones={CATEGORIAS}
          vacia="Todas"
          valor={filtros.categoria}
        />
        <label>
          Cliente
          <input name="cliente" defaultValue={filtros.cliente} />
        </label>
        <label>
          Título
          <input name="titulo" defaultValue={filtros.titulo} />
        </label>
        <button>Filtrar</button>
      </form>
      {!respuesta.ok ? (
        <p role="alert" className="aviso error">
          {mensaje(respuesta.codigo)}
        </p>
      ) : respuesta.datos.length === 0 ? (
        <p className="aviso">
          {Object.keys(filtros).length > 0
            ? "No hay tickets que coincidan con los filtros."
            : "Todavía no hay tickets."}
        </p>
      ) : (
        <Tabla tickets={respuesta.datos} />
      )}
    </>
  );
}

function Tabla({ tickets }: { tickets: Ticket[] }) {
  return (
    <div className="tabla">
      <table>
        <thead>
          <tr>
            <th>Id</th>
            <th>Título</th>
            <th>Cliente</th>
            <th>Prioridad</th>
            <th>Categoría</th>
            <th>Estado</th>
            <th>Nivel</th>
            <th>Vence primera respuesta</th>
            <th>Vence resolución</th>
          </tr>
        </thead>
        <tbody>
          {tickets.map((ticket) => (
            <tr key={ticket.id}>
              <td>{ticket.id}</td>
              <td className="texto">
                <Link href={`/tickets/${ticket.id}`} prefetch={false}>
                  {ticket.titulo}
                </Link>
              </td>
              <td className="texto">{ticket.cliente}</td>
              <td>{ticket.prioridad}</td>
              <td>{ticket.categoria}</td>
              <td>{ticket.estado}</td>
              <td>{ticket.nivel}</td>
              <td>{fechaUtc(ticket.vence_primera_respuesta)}</td>
              <td>{fechaUtc(ticket.vence_resolucion)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
