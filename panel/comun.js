export const metodos = {
  fijo: ['Fijo', 'rows-3', 'blue'],
  fijo_solapamiento: ['Fijo con solapamiento', 'square-stack', 'purple'],
  oracion: ['Por oración', 'text-align-start', 'orange'],
  recursivo: ['Recursivo', 'git-fork', 'cyan'],
  semantico: ['Semántico', 'brain-circuit', 'teal'],
  hibrido: ['Híbrido', 'blocks', 'pink'],
}

export const icono = (nombre) => `<svg aria-hidden="true"><use href="iconos.svg#${nombre}"/></svg>`

export const escapar = (texto) =>
  String(texto).replace(
    /[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c],
  )

export const numero = (n, decimales = 1) =>
  n.toLocaleString('es-ES', { maximumFractionDigits: decimales, useGrouping: false })
export const porc = (n) => numero(n * 100) + '%'
export const id = (n) => '#' + String(n).padStart(2, '0')
export const media = (filas, clave) => filas.reduce((s, f) => s + f[clave], 0) / filas.length
export const tiempo = (fila) => fila.corte_ms + fila.indexacion_y_busqueda_ms
export const nombreModelo = (m) => (m === 'llama-3.2-1b' ? 'Llama 3.2 1B' : escapar(m))
export const fecha = (f) =>
  new Date(f)
    .toLocaleString('es-PE', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      hourCycle: 'h23',
      timeZone: 'America/Lima',
    })
    .replace(' de ', ' ')
    .replace(' de ', ' ')

export function metodo(clave) {
  const [nombre, dibujo, tono] = metodos[clave]
  return `<span class="method"><span class="symbol ${tono}">${icono(dibujo)}</span>${nombre}</span>`
}

export function selector(tipo, etiqueta, opciones, actual, dibujo = '') {
  return `<label class="select">${dibujo ? icono(dibujo) : ''}
    <select id="${tipo}" aria-label="${etiqueta}">${opciones
      .map(
        ([valor, texto]) =>
          `<option value="${escapar(valor)}" ${valor === actual ? 'selected' : ''}>${texto}</option>`,
      )
      .join('')}</select>${icono('chevron-down')}</label>`
}
