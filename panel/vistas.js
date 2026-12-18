import {
  escapar,
  fecha,
  icono,
  id,
  media,
  metodo,
  metodos,
  nombreModelo,
  numero,
  porc,
  selector,
  tiempo,
} from './comun.js'
import { aciertos, evolucion, histograma } from './graficos.js'

function indicadores(r) {
  const datos = [
    ['message-circle-question-mark', 'blue', 'Preguntas', r.preguntas],
    ['layers', 'purple', 'Métodos', r.metricas.length],
    ['target', 'teal', 'Hit@1 promedio', porc(media(r.metricas, 'hit_1'))],
    ['chart-no-axes-column', 'orange', 'Hit@3 promedio', porc(media(r.metricas, 'hit_3'))],
  ]
  return `<div class="stats">${datos
    .map(
      ([dibujo, tono, etiqueta, valor]) =>
        `<div class="card stat"><span class="symbol ${tono}">${icono(dibujo)}</span>
      <div>${etiqueta}<strong>${valor}</strong></div></div>`,
    )
    .join('')}</div>`
}

function tabla(filas, orden, direccion) {
  const columnas = [
    ['metodo', 'Método'],
    ['fragmentos', 'Fragmentos'],
    ['hit_1', 'Hit@1'],
    ['hit_3', 'Hit@3'],
    ['precision_3', 'Precisión@3'],
    ['mrr', 'MRR'],
    ['integridad', 'Integridad'],
    ['tiempo', 'Tiempo (ms)'],
  ]
  const datos = filas.map((f) => ({ ...f, tiempo: tiempo(f) }))
  if (orden)
    datos.sort(
      (a, b) =>
        direccion *
        (orden === 'metodo'
          ? metodos[a.metodo][0].localeCompare(metodos[b.metodo][0], 'es')
          : a[orden] - b[orden]),
    )
  const celda = (n) =>
    `<div class="progress">${porc(n)}<span><i style="width:${n * 100}%"></i></span></div>`
  return `<section class="card results">
    <div class="section-title">
      <h2>Comparativa por método</h2>
      <a href="#respuestas" class="link">Ver respuestas ${icono('arrow-right')}</a>
    </div>
    <div class="scroll"><table aria-label="Comparativa por método">
    <thead><tr>${columnas
      .map(([clave, nombre]) => {
        const activo = orden === clave
        const sentido = direccion === 1 ? 'ascending' : 'descending'
        return `<th scope="col" ${activo ? 'aria-sort="' + sentido + '"' : ''}>
        <button data-orden="${clave}">${nombre}${icono(activo ? (direccion === 1 ? 'arrow-up' : 'arrow-down') : 'arrow-up-down')}</button></th>`
      })
      .join('')}<th scope="col"><span class="sr-only">Ver respuestas</span></th></tr></thead>
    <tbody>${datos
      .map(
        (f) => `<tr data-metodo="${f.metodo}">
      <th scope="row"><button data-metodo="${f.metodo}" title="Ver respuestas de este método">${metodo(f.metodo)}</button></th>
      <td>${f.fragmentos}</td><td>${celda(f.hit_1)}</td><td>${celda(f.hit_3)}</td>
      <td>${porc(f.precision_3)}</td><td>${f.mrr.toFixed(3).replace('.', ',')}</td>
      <td>${porc(f.integridad)}</td><td>${numero(f.tiempo, 2)}</td><td>${icono('chevron-right')}</td>
    </tr>`,
      )
      .join('')}</tbody></table></div></section>`
}

export function resumen(r, detalles, estado) {
  return (
    indicadores(r) +
    `<div class="charts">${aciertos(r.metricas)}${histograma(detalles, estado.filtro)}</div>` +
    tabla(r.metricas, estado.orden, estado.direccion)
  )
}

export function historial(registros, detalles, estado) {
  return `<div class="charts">${evolucion(registros, estado.metrica)}${histograma(detalles, estado.filtro)}</div>
    <section class="card results"><div class="section-title"><h2>Ejecuciones guardadas</h2></div>
    <div class="scroll"><table aria-label="Ejecuciones guardadas">
    <thead><tr><th>Ejecución</th><th>Fecha y hora</th><th>Modelo generador</th><th>Preguntas</th>
      <th>Hit@1</th><th>Hit@3</th><th>MRR</th><th>Detalle</th></tr></thead>
    <tbody>${registros
      .map(
        (r) => `<tr data-ejecucion="${r.id}" class="${r.id === estado.run ? 'selected' : ''}">
      <th scope="row">${id(r.id)}</th><td>${fecha(r.fecha)}</td>
      <td>${r.modelos.map(nombreModelo).join(', ') || 'Solo recuperación'}</td><td>${r.preguntas}</td>
      <td>${porc(media(r.metricas, 'hit_1'))}</td><td>${porc(media(r.metricas, 'hit_3'))}</td>
      <td>${numero(media(r.metricas, 'mrr'), 3)}</td>
      <td><button class="link" data-ejecucion="${r.id}">Abrir ${icono('arrow-right')}</button></td>
    </tr>`,
      )
      .join('')}</tbody></table></div></section>`
}

function evidencia(resultado, caso) {
  return `<details><summary>Ver fragmentos ${icono('chevron-down')}</summary>
    ${caso.top
      .map(
        (item, i) => `<div class="excerpt">
      <strong>${i + 1}. Fragmento ${item.fragmento} · Coseno ${numero(item.coseno, 5)}
      ${item.relevante ? ' · Evidencia completa' : ''}</strong>
      <p>${escapar(resultado.fragmentos[item.fragmento - 1])}</p></div>`,
      )
      .join('')}
    </details>`
}

export function respuestas(r, detalles, estado) {
  const claves = Object.keys(detalles)
  const casos = detalles[claves[0]].consultas
  const indice = estado.pregunta
  const preguntas = casos.map((c, i) => [i, `${i + 1}. ${escapar(c.pregunta)}`])
  const opciones = claves.map((k) => [k, metodos[k][0]])
  return `<section class="card question">
    <div class="section-title">
      <h2>Pregunta ${indice + 1} de ${casos.length}</h2>
      <div class="actions">
        <button class="btn" data-paso="-1" aria-label="Pregunta anterior" ${indice === 0 ? 'disabled' : ''}>${icono('chevron-left')}</button>
        <button class="btn" data-paso="1" aria-label="Siguiente pregunta" ${indice === casos.length - 1 ? 'disabled' : ''}>${icono('chevron-right')}</button>
      </div>
    </div>
    ${selector('pregunta', 'Pregunta del PDF', preguntas, indice)}
    <p><strong>Referencia del PDF</strong> ${escapar(casos[indice].evidencia)}</p>
  </section>
  <section class="card answers">
    <div class="section-title"><h2>${r.modelos.length ? 'Respuestas por modelo' : 'Fragmentos recuperados'}</h2>
      ${selector('metodo', 'Método de fragmentación', [['', 'Todos los métodos'], ...opciones], estado.metodo)}
    </div>
    <p class="note">${r.modelos.length ? 'Compara las respuestas generadas con la referencia. La posición indica dónde se encontró la evidencia completa.' : 'Esta ejecución solo evaluó la búsqueda. Para generar respuestas, ejecuta main.py con --respuestas.'}</p>
    ${(estado.metodo ? [estado.metodo] : claves)
      .map((k) => {
        const resultado = detalles[k]
        const c = resultado.consultas[indice]
        const pos = c.primera_posicion
        return `<article>
        <h3>${metodo(k)}<span class="tag ${pos && pos <= 3 ? 'teal' : 'orange'}">
        ${pos ? 'Evidencia en posición ' + pos : 'Evidencia dividida'}</span></h3>
        ${r.modelos.map((m) => `<p><strong>${nombreModelo(m)}</strong> ${escapar(c.respuestas?.[m] ?? 'Sin respuesta')}</p>`).join('')}
        ${evidencia(resultado, c)}</article>`
      })
      .join('')}</section>`
}

export function parametros(r) {
  const p = r.parametros
  const g = p.generacion
  const filas = [
    ['Documento', r.documento],
    ['Modelo de búsqueda', r.embeddings],
  ]
  if (p.tamano)
    filas.push(
      ['Tamaño máximo', p.tamano + ' caracteres'],
      ['Solapamiento', p.solapamiento + ' caracteres'],
      ['Umbral semántico', numero(p.umbral, 4)],
    )
  if (g)
    filas.push(
      ['Modelos generadores', g.modelos.join(', ')],
      ['Fragmentos enviados', g.fragmentos],
      ['Temperatura', numero(g.temperatura, 4)],
      ['Máximo de tokens', g.max_tokens],
      ['Puerto local', g.puerto],
      ['Instrucción', g.instruccion],
    )
  return `<div class="section-title"><h2 id="titulo-parametros">Parámetros · ${id(r.id)}</h2>
    <form method="dialog"><button aria-label="Cerrar">${icono('x')}</button></form></div>
    <dl>${filas.map(([k, v]) => `<dt>${k}</dt><dd>${escapar(v)}</dd>`).join('')}</dl>
    <p>${p.tamano ? 'Para la próxima ejecución, edita parametros.json.' : 'Esta ejecución es anterior al registro de parámetros.'}</p>`
}
