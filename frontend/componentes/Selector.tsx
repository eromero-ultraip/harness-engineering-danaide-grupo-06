type Props = {
  etiqueta: string;
  nombre: string;
  opciones: string[];
  vacia: string;
  valor?: string;
};

export function Selector({ etiqueta, nombre, opciones, vacia, valor }: Props) {
  return (
    <label>
      {etiqueta}
      <select name={nombre} defaultValue={valor ?? ""}>
        <option value="">{vacia}</option>
        {opciones.map((opcion) => (
          <option key={opcion}>{opcion}</option>
        ))}
      </select>
    </label>
  );
}
