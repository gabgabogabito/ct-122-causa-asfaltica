"""Servidor local del visor. Usa el entorno de Modelo y el checkpoint del proyecto."""

import argparse
import cgi
import json
import mimetypes
import shutil
import tempfile
import threading
import traceback
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


HERE = Path(__file__).resolve().parent
UPLOAD_LIMIT = 160 * 1024**2
ANALYSIS_LOCK = threading.Lock()
STATIC_EXTENSIONS = {".html", ".js", ".css", ".svg", ".jpg", ".png", ".gif", ".woff2", ".ico", ".webp", ".onnx", ".json"}
BROWSER_MODULES = {"geometria_fan.py", "motor_geometria.py", "medicion.py", "space-grotesk-OFL.txt"}


class Visor(BaseHTTPRequestHandler):
    server_version = "ChapaTuBache/1"

    def respond(self, code, mime, length):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(length))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def json_response(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
        self.respond(code, "application/json; charset=utf-8", len(body))
        self.wfile.write(body)

    def local_host(self):
        port = self.server.server_port
        return self.headers.get("Host", "") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        if not self.local_host():
            return self.send_error(HTTPStatus.FORBIDDEN)
        name = unquote(urlsplit(self.path).path)
        if name == "/api/estado":
            return self.json_response(200, {"aplicacion": "chapa-tu-bache", "local": True})
        path = (HERE / (name.lstrip("/") or "index.html")).resolve()
        servable = path.suffix in STATIC_EXTENSIONS or (path.parent == HERE and path.name in BROWSER_MODULES)
        if not path.is_relative_to(HERE) or not servable or not path.is_file():
            return self.send_error(HTTPStatus.NOT_FOUND)
        self.respond(200, mimetypes.guess_type(path.name)[0] or "application/octet-stream", path.stat().st_size)
        with path.open("rb") as source:
            shutil.copyfileobj(source, self.wfile)

    def do_POST(self):
        if not self.local_host() or self.headers.get("Origin") not in (None, "http://" + self.headers.get("Host", "")):
            return self.json_response(403, {"error": "Abre el visor desde la dirección local que indica el lanzador."})
        if urlsplit(self.path).path != "/api/analizar":
            return self.json_response(404, {"error": "Ruta inexistente."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            size = 0
        if size <= 0 or size > UPLOAD_LIMIT:
            return self.json_response(413, {"error": "Selecciona un par RGB y XYZ de hasta 160 MiB en total."})
        mime, params = cgi.parse_header(self.headers.get("Content-Type", ""))
        if mime != "multipart/form-data" or not params.get("boundary"):
            return self.json_response(415, {"error": "El formulario debe contener los archivos RGB y XYZ."})
        if not ANALYSIS_LOCK.acquire(blocking=False):
            return self.json_response(409, {"error": "Hay un análisis en curso. Vuelve a intentarlo cuando termine."})
        try:
            self.connection.settimeout(180)
            form = cgi.FieldStorage(fp=self.rfile, headers=self.headers,
                                    environ={"REQUEST_METHOD": "POST"}, limit=size, max_num_fields=2)
            if set(form.keys()) != {"rgb", "xyz"}:
                raise ValueError("Selecciona exactamente una imagen RGB y una nube XYZ.")
            with tempfile.TemporaryDirectory(prefix="chapa-bache-") as folder:
                paths = []
                for key in ("rgb", "xyz"):
                    item = form[key]
                    if isinstance(item, list) or not item.filename or item.file is None:
                        raise ValueError(f"Revisa el archivo {key.upper()}.")
                    dest = Path(folder) / ("entrada.png" if key == "rgb" else "entrada.mat")
                    with dest.open("wb") as out:
                        shutil.copyfileobj(item.file, out)
                    if not dest.stat().st_size:
                        raise ValueError(f"El archivo {key.upper()} está vacío.")
                    paths.append(dest)
                from motor import analizar
                result = analizar(*paths)
            self.json_response(200, result)
        except (ValueError, EOFError, SyntaxError) as exc:
            self.json_response(422, {"error": str(exc) or "Los archivos no se pudieron interpretar."})
        except (TimeoutError, ConnectionError):
            self.close_connection = True
        except Exception:
            traceback.print_exc()
            self.json_response(500, {"error": "El motor local no pudo completar el análisis. Revisa la terminal del visor."})
        finally:
            ANALYSIS_LOCK.release()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--puerto", type=int, default=8765)
    parser.add_argument("--abrir", action="store_true")
    args = parser.parse_args()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.puerto), Visor)
    except OSError as exc:
        import errno
        if exc.errno != errno.EADDRINUSE:
            raise
        server = ThreadingHTTPServer(("127.0.0.1", 0), Visor)
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"Chapa Tu Bache · {url}\nMantén esta terminal abierta. Ctrl+C cierra el visor.", flush=True)
    if args.abrir:
        threading.Timer(0.4, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
