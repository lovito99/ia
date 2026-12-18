import { escapar, fecha, icono, id, selector } from './comun.js'
import { resumen, respuestas, historial, parametros } from './vistas.js'

const $ = (s) => document.querySelector(s)
const titulos = {
  resumen: 'Resultados de evaluación',
  respuestas: 'Respuestas por pregunta',
  historial: 'Historial de evaluaciones',
}
const estado = { pregunta: 0, metodo: '', filtro: '', orden: '', direccion: 1, metrica: 'tiempo' }
let registros = [],
  actual,
  detalles
const pagina = () =>
  ['respuestas', 'historial'].includes(location.hash.slice(1)) ? location.hash.slice(1) : 'resumen'

function cabecera() {
  const opciones = registros.map((r, i) => [
    r.id,
    `Ejecución ${id(r.id)}${i || window.innerWidth < 380 ? '' : ' (última)'}`,
  ])
  const modelo = actual.embeddings.split('/').pop().replace('paraphrase-multilingual-', '')
  $('#encabezado').innerHTML = `<div class="heading">
    <div><h1>${titulos[pagina()]}</h1>
      <div class="metadata">
        <span>${icono('calendar-days')}${fecha(actual.fecha)}</span>
        <span title="${escapar(actual.embeddings)}">${icono('cpu')}${escapar(modelo)}</span>
        <button data-dialog="parametros">${icono('sliders-horizontal')}Parámetros</button>
      </div>
    </div>
    <div class="actions">
      ${selector('ejecucion', 'Ejecución', opciones, actual.id, 'rotate-ccw-clock')}
      <button class="btn primary" id="descargar">${icono('download')}Exportar CSV</button>
    </div></div>`
}

function render() {
  if (!actual) return
  const p = pagina()
  document.title = titulos[p] + ' · RAG Lab'
  document.querySelectorAll('nav a').forEach((a) => {
    if (a.hash === '#' + p) a.setAttribute('aria-current', 'page')
    else a.removeAttribute('aria-current')
  })
  const foco = document.activeElement
  cabecera()
  $('#vista').innerHTML =
    p === 'resumen'
      ? resumen(actual, detalles, estado)
      : p === 'historial'
        ? historial(registros, detalles, estado)
        : respuestas(actual, detalles, estado)
  if (foco.id) document.getElementById(foco.id)?.focus({ preventScroll: true })
  for (const clave of ['orden', 'paso']) {
    if (foco.dataset[clave])
      $(`button[data-${clave}="${foco.dataset[clave]}"]`)?.focus({ preventScroll: true })
  }
}

async function leer(ruta) {
  const res = await fetch('/api/ejecuciones' + ruta)
  if (!res.ok) throw new Error('No se pudieron leer los resultados de SQLite.')
  return res.json()
}

async function cargar(run, abrir = false) {
  const mensaje = $('#estado')
  try {
    if (!registros.length) registros = await leer('')
    if (!registros.length) {
      mensaje.innerHTML =
        'Aún no hay evaluaciones. Ejecuta <code>.venv/bin/python main.py</code> y actualiza la página.'
      return
    }
    const elegido = registros.find((r) => r.id === run) ?? registros[0]
    estado.run = elegido.id
    const datos = await leer('/' + elegido.id)
    if (estado.run !== elegido.id) return
    actual = elegido
    detalles = datos
    estado.pregunta = 0
    estado.metodo = ''
    estado.filtro = ''
    mensaje.textContent = ''
    if (abrir) location.hash = 'resumen'
    render()
  } catch (error) {
    mensaje.innerHTML =
      'Error al cargar la evaluación. Comprueba que el panel esté en marcha. <button class="link" id="reintentar">Reintentar</button>'
    if (actual) $('#ejecucion').value = actual.id
    console.error(error)
  }
}

function descargar() {
  const p = pagina()
  let filas
  if (p === 'respuestas') {
    filas = [['ejecucion', 'metodo', 'pregunta', 'referencia', 'posicion', 'modelo', 'respuesta']]
    for (const [metodo, datos] of Object.entries(detalles)) {
      if (estado.metodo && metodo !== estado.metodo) continue
      for (const c of datos.consultas) {
        for (const modelo of actual.modelos.length ? actual.modelos : ['']) {
          filas.push([
            actual.id,
            metodo,
            c.pregunta,
            c.evidencia,
            c.primera_posicion,
            modelo,
            c.respuestas?.[modelo],
          ])
        }
      }
    }
  } else {
    const claves = Object.keys(actual.metricas[0])
    filas = [['ejecucion', 'fecha', ...claves]]
    for (const r of p === 'historial' ? registros : [actual]) {
      for (const f of r.metricas) filas.push([r.id, r.fecha, ...claves.map((k) => f[k])])
    }
  }
  function campo(v) {
    const texto = String(v ?? '').replaceAll('"', '""')
    return '"' + (/^\s*[=+@-]/.test(texto) ? "'" : '') + texto + '"'
  }
  const csv = filas.map((f) => f.map(campo).join(',')).join('\r\n')
  const enlace = document.createElement('a')
  enlace.href = URL.createObjectURL(new Blob(['\ufeff', csv], { type: 'text/csv;charset=utf-8' }))
  enlace.download = p === 'historial' ? 'historial.csv' : `${p}-${actual.id}.csv`
  enlace.click()
  setTimeout(() => URL.revokeObjectURL(enlace.href), 1000)
}

document.addEventListener('click', (e) => {
  const boton = e.target.closest('button, tr[data-metodo], tr[data-ejecucion]')
  if (!boton) return
  const d = boton.dataset
  if (d.dialog) {
    const dialogo = document.getElementById(d.dialog)
    if (d.dialog === 'parametros') dialogo.innerHTML = parametros(actual)
    dialogo.showModal()
  } else if (boton.id === 'reintentar') cargar(estado.run)
  else if (boton.id === 'descargar') descargar()
  else if (d.ejecucion) cargar(Number(d.ejecucion), true)
  else if (d.metodo) {
    estado.metodo = d.metodo
    location.hash = 'respuestas'
  } else if (d.orden) {
    estado.direccion = estado.orden === d.orden ? -estado.direccion : d.orden === 'metodo' ? 1 : -1
    estado.orden = d.orden
    render()
  } else if (d.paso) {
    estado.pregunta += Number(d.paso)
    render()
  }
})
document.addEventListener('change', (e) => {
  const { id, value } = e.target
  if (id === 'ejecucion') return cargar(Number(value))
  estado[id] = id === 'pregunta' ? Number(value) : value
  render()
})
window.addEventListener('hashchange', () => {
  if (pagina() !== 'respuestas') estado.metodo = ''
  render()
  window.scrollTo(0, 0)
})
cargar()
