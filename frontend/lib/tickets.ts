export const PRIORIDADES = ["baja", "media", "alta", "urgente"];
export const CATEGORIAS = ["acceso", "hardware", "software", "conectividad"];
export const NIVEL_MAXIMO = 3;

export type Ticket = {
  id: number;
  titulo: string;
  cliente: string;
  descripcion: string;
  prioridad: string;
  categoria: string;
  estado: string;
  nivel: number;
  creado: string;
  vence_primera_respuesta: string;
  vence_resolucion: string;
};

export type Escalamiento = { nivel: number; momento: string; agente: string };
