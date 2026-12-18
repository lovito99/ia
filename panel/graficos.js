import { metodos, numero, porc, id, media, tiempo, selector } from './comun.js'

function escala(maximo, formato, divisiones = 4) {
  return `<div class="axis" aria-hidden="true">${Array.from(
    { length: divisiones + 1 },
    (_, i) => `<div><span>${formato(maximo * (1 - i / divisiones))}</span></div>`,
  ).join('')}</div>`
}

function barra(valor, color) {
  return `<div class="bar ${color}" style="height:${valor * 100}%"></div>`
}

function grupo(texto, titulo, contenido) {
  return `<div class="group" tabindex="0" role="img" aria-label="${titulo}">
    <span class="tooltip" aria-hidden="true">${titulo}</span>
    ${contenido}<span class="xlabel" aria-hidden="true">${texto}</span></div>`
}

export function aciertos(filas) {
  return `<section class="card chart">
    <div class="section-title">
      <h2>Aciertos por método</h2>
      <div class="legend"><span>Hit@1</span><span>Hit@3</span></div>
    </div>
    <div class="plot hits">
      ${escala(1, porc)}
      ${filas
        .map((f) => {
          const nombre = metodos[f.metodo][0]
          const texto = f.metodo === 'fijo_solapamiento' ? 'Fijo + solap.' : nombre
          return grupo(
            texto,
            `${nombre} · Hit@1 ${porc(f.hit_1)} · Hit@3 ${porc(f.hit_3)}`,
            barra(f.hit_1, 'first') + barra(f.hit_3, 'third'),
          )
        })
        .join('')}
    </div>
  </section>`
}

export function histograma(detalles, filtro) {
  const claves = Object.keys(detalles)
  const valores = (filtro ? [filtro] : claves).flatMap((clave) =>
    detalles[clave].consultas.flatMap((caso) => caso.top.map((item) => item.coseno)),
  )
  // Intervalos de 0,05. El valor 1 pertenece al último intervalo.
  const indices = valores.map((v) => Math.max(-20, Math.min(19, Math.floor(v * 20))))
  const inicio = Math.floor(Math.min(...indices) / 2) * 2
  const fin = Math.ceil((Math.max(...indices) + 1) / 2) * 2
  const bins = Array(fin - inicio).fill(0)
  for (const i of indices) bins[i - inicio]++
  const maximo = Math.ceil(Math.max(...bins) / 4) * 4
  const paso = bins.length > 18 ? 4 : 2
  return `<section class="card chart distribution">
    <div class="section-title">
      <h2>Distribución de similitud</h2>
      ${selector('filtro', 'Método del histograma', [['', 'Todos'], ...claves.map((k) => [k, metodos[k][0]])], filtro)}
    </div>
    <div class="plot hist">
      ${escala(maximo, numero)}
      ${bins
        .map((cantidad, i) => {
          const base = (inicio + i) / 20
          const titulo = `${numero(base, 2)} – ${numero(base + 0.05, 2)} · ${cantidad} resultados`
          return grupo(i % paso === 0 ? numero(base) : '', titulo, barra(cantidad / maximo, 'frequency'))
        })
        .join('')}
      <span class="xlabel end">${numero(fin / 20)}</span>
    </div>
    <div class="caption">Similitud coseno · ${valores.length} resultados</div>
  </section>`
}

export function evolucion(registros, clave) {
  const tasa = clave !== 'tiempo'
  const valores = registros
    .slice(0, 12)
    .reverse()
    .map((r) => ({
      numero: r.id,
      valor: tasa
        ? media(r.metricas, clave)
        : media(
            r.metricas.map((f) => ({ tiempo: tiempo(f) })),
            clave,
          ),
    }))
  const maximo = tasa ? 1 : Math.ceil(Math.max(...valores.map((f) => f.valor)) / 40) * 40 || 1
  return `<section class="card chart">
    <div class="section-title">
      <h2>Promedio por ejecución</h2>
      ${selector(
        'metrica',
        'Métrica del historial',
        [
          ['tiempo', 'Tiempo (ms)'],
          ['hit_1', 'Hit@1'],
          ['hit_3', 'Hit@3'],
          ['mrr', 'MRR'],
        ],
        clave,
      )}
    </div>
    <div class="plot trend">
      ${escala(maximo, tasa && clave !== 'mrr' ? porc : (v) => numero(v, 2))}
      ${valores
        .map(({ numero: n, valor }) =>
          grupo(
            id(n),
            `Ejecución ${id(n)} · ${tasa ? (clave === 'mrr' ? numero(valor, 3) : porc(valor)) : numero(valor) + ' ms'}`,
            barra(valor / maximo, 'first'),
          ),
        )
        .join('')}
    </div>
    <div class="caption">${valores.length === 1 ? 'Una ejecución' : 'Últimas ' + valores.length + ' ejecuciones'} · Todos los métodos</div>
  </section>`
}
