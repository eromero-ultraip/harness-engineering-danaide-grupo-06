import { ingresar } from "@/app/acciones";
import { Formulario } from "@/componentes/Formulario";

export default function Ingreso() {
  return (
    <main className="angosto">
      <h1>Mesa de Ayuda</h1>
      <Formulario accion={ingresar} boton="Ingresar">
        <label>
          Usuario
          <input name="usuario" autoComplete="username" />
        </label>
        <label>
          Contraseña
          <input name="contrasena" type="password" autoComplete="current-password" />
        </label>
      </Formulario>
    </main>
  );
}
