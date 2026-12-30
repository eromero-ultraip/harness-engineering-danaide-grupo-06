/** La API manda siempre AAAA-MM-DDTHH:MM:SSZ. */
export function fechaUtc(texto: string): string {
  const [fecha, hora] = texto.replace("Z", "").split("T");
  return `${fecha.split("-").reverse().join("/")} ${hora} UTC`;
}
