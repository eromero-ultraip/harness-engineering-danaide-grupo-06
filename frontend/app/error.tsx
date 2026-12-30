"use client";

import { GENERICO } from "@/lib/mensajes";

export default function ErrorGeneral() {
  return (
    <main className="angosto">
      <h1>Algo salió mal</h1>
      <p role="alert" className="aviso error">{GENERICO}</p>
    </main>
  );
}
