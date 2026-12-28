import { notFound } from "next/navigation";
import { escalar } from "@/app/acciones";
import { Formulario } from "@/componentes/Formulario";
import { conSesion, type Rechazo } from "@/lib/api";
import { fechaUtc } from "@/lib/fechas";
import { NIVEL_MAXIMO, type Escalamiento, type Ticket } from "@/lib/tickets";

export default async function Detalle({ params }: { params: Promise<{ id: string }> }) {
  const ruta = `/tickets/${(await params).id}`;
  const [consulta, historial] = await Promise.all([
    conSesion<Ticket>(ruta),
    conSesion<Escalamiento[]>(`${ruta}/escalamientos`),
  ]);
  if (!consulta.ok || !historial.ok) {
    const { estado } = consulta.ok ? (historial as Rechazo) : consulta;
    if (estado >= 500) {
      throw new Error("La API no pudo devolver el ticket");
    }
    notFound();
  }
  const ticket = consulta.datos;
  const enMaximo = ticket.nivel >= NIVEL_MAXIMO;

  return (
    <>
      <h1>
        #{ticket.id} {ticket.titulo}
      </h1>
      <dl>
        <Dato etiqueta="Cliente" valor={ticket.cliente} />
        <Dato etiqueta="Prioridad" valor={ticket.prioridad} />
        <Dato etiqueta="Categoría" valor={ticket.categoria} />
        <Dato etiqueta="Estado" valor={ticket.estado} />
        <Dato etiqueta="Nivel" valor={ticket.nivel} />
        <Dato etiqueta="Creado" valor={fechaUtc(ticket.creado)} />
        <Dato etiqueta="Vence primera respuesta" valor={fechaUtc(ticket.vence_primera_respuesta)} />
        <Dato etiqueta="Vence resolución" valor={fechaUtc(ticket.vence_resolucion)} />
        <Dato etiqueta="Descripción" valor={ticket.descripcion} ancho />
      </dl>

      <h2>Escalamiento</h2>
      {enMaximo && <p>El ticket está en el nivel máximo.</p>}
      <Formulario accion={escalar.bind(null, ticket.id)} boton={enMaximo ? undefined : "Escalar"} />

      <h2>Historial de escalamientos</h2>
      {historial.datos.length === 0 ? (
        <p>Este ticket nunca se escaló.</p>
      ) : (
        <div className="tabla">
          <table>
            <thead>
              <tr>
                <th>Nivel</th>
                <th>Momento</th>
                <th>Agente</th>
              </tr>
            </thead>
            <tbody>
              {historial.datos.map((entrada) => (
                <tr key={entrada.nivel}>
                  <td>{entrada.nivel}</td>
                  <td>{fechaUtc(entrada.momento)}</td>
                  <td>{entrada.agente}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}

type PropsDato = { etiqueta: string; valor: string | number; ancho?: boolean };

function Dato({ etiqueta, valor, ancho }: PropsDato) {
  return (
    <div className={ancho ? "ancho" : undefined}>
      <dt>{etiqueta}</dt>
      <dd>{valor}</dd>
    </div>
  );
}
