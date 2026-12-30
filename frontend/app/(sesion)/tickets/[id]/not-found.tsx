import Link from "next/link";

export default function NoEncontrado() {
  return (
    <>
      <h1>No se encontró el ticket</h1>
      <p>
        El identificador no existe o está mal escrito. <Link href="/tickets">Volver al listado</Link>
      </p>
    </>
  );
}
