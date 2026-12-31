/** Recorta un texto para metadatos: una sola línea y como máximo `maximo` caracteres. */
export function resumir(texto: string, maximo = 160) {
  const limpio = texto.replace(/\s+/g, " ").trim();
  return limpio.length <= maximo ? limpio : `${limpio.slice(0, maximo - 1).trimEnd()}…`;
}

/** Separa por líneas en blanco. */
export function separarParrafos(texto: string) {
  return texto
    .split(/\r?\n\s*\n/)
    .map((parrafo) => parrafo.trim())
    .filter(Boolean);
}

const ROMANOS = [
  [10, "X"],
  [9, "IX"],
  [5, "V"],
  [4, "IV"],
  [1, "I"],
] as const;

export function numeroRomano(numero: number) {
  let resto = numero;
  let resultado = "";
  for (const [valor, simbolo] of ROMANOS) {
    while (resto >= valor) {
      resultado += simbolo;
      resto -= valor;
    }
  }
  return resultado;
}
