import { exigirSesion } from "@/lib/api";

export default async function Listado() {
  await exigirSesion();
  return <h1>Tickets</h1>;
}
