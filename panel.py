"""Panel local de solo lectura. No publica el directorio del proyecto ni la base."""

import argparse
import errno
import json
import re
import sqlite3
from contextlib import closing
from http.client import HTTPConnection, HTTPException
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from historial import BASE, BD, SALIDA, detalle, historial


class Panel(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE / "panel"), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        ruta = urlsplit(self.path).path
        if ruta == "/ins_pacientes.pdf":
            self.enviar((BASE / "ins_pacientes.pdf").read_bytes(), "application/pdf")
        elif ruta.startswith("/api/"):
            self.consultar(ruta)
        else:
            super().do_GET()

    def consultar(self, ruta):
        consulta = re.fullmatch(r"/api/ejecuciones/([0-9]{1,16})", ruta)
        if not consulta and ruta != "/api/ejecuciones":
            self.send_error(404)
            return
        datos = {} if consulta else []
        archivo = SALIDA / BD
        if archivo.exists():
            try:
                with closing(sqlite3.connect(archivo.as_uri() + "?mode=ro", uri=True)) as db:
                    datos = detalle(db, int(consulta[1])) if consulta else historial(db)
            except sqlite3.Error:
                self.send_error(500, "Error al leer SQLite")
                return
        if consulta and not datos:
            self.send_error(404)
            return
        self.enviar(json.dumps(datos).encode(), "application/json")

    def enviar(self, contenido, tipo):
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(contenido)))
        self.end_headers()
        self.wfile.write(contenido)


def panel_activo(puerto):
    """Comprueba que el servicio local sirve la portada de este panel."""
    portada = (BASE / "panel" / "index.html").read_bytes()
    try:
        with closing(HTTPConnection("127.0.0.1", puerto, timeout=2)) as conexion:
            conexion.request("GET", "/")
            with conexion.getresponse() as respuesta:
                return respuesta.status == 200 and respuesta.read(len(portada) + 1) == portada
    except (OSError, HTTPException):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--puerto", type=int, default=8765)
    args = parser.parse_args()
    try:
        servidor = ThreadingHTTPServer(("127.0.0.1", args.puerto), Panel)
    except OSError as error:
        if error.errno != errno.EADDRINUSE:
            raise
        if panel_activo(args.puerto):
            print(f"El panel ya está activo. Abre http://127.0.0.1:{args.puerto}/")
            return
        alternativo = 8766 if args.puerto == 8765 else 8765
        parser.error(
            f"El puerto {args.puerto} está ocupado. "
            f"Prueba con .venv/bin/python panel.py --puerto {alternativo}"
        )
    with servidor:
        print(f"Panel en http://127.0.0.1:{servidor.server_port}/", flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
