"""Puente de solo lectura del curso. No importa ni ejecuta archivos del estudiante."""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
from urllib.parse import urlsplit
import webbrowser

BASE = Path(__file__).resolve().parents[1]
CONFIG = json.loads((BASE/"plataforma.json").read_text(encoding="utf8"))
CURSO = CONFIG["curso"]
ARCHIVOS = {"main": "main.py", "extra": "labs/extra.py"}
ARCHIVOS.update({nombre: nombre + ".py" for nombre in ("operaciones", "menu", "validaciones", "pruebas")})
ARCHIVOS.update({f"final-{nombre}": f"entrega/centro/{nombre}.py" for nombre in
                 ("__init__", "__main__", "menu", "operaciones", "validaciones", "pruebas")})
ARCHIVOS["final-readme"] = "entrega/README.md"
for unidad in range(1, 13):
    for numero in range(1, 9):
        clave = f"{unidad:02}.{numero}"
        ARCHIVOS[clave] = f"labs/{clave}.py"
    if unidad > 1:
        ARCHIVOS[f"extra{unidad:02}"] = f"labs/extra{unidad:02}.py"


def sesion(nueva=False):
    ruta = BASE/".curso/servidor.json"
    ruta.parent.mkdir(exist_ok=True)
    if ruta.is_symlink():
        raise ValueError("La ruta de sesión no puede ser un enlace.")
    if ruta.exists() and not nueva:
        valor = json.loads(ruta.read_text())["token"]
        if re.fullmatch("[a-f0-9]{32}",valor):
            return valor
    token = secrets.token_hex(16)
    tmp=ruta.with_name(secrets.token_hex(10))
    with os.fdopen(os.open(tmp, os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),"w") as f:
        json.dump({"token":token},f)
    tmp.replace(ruta)
    return token


def leer(nombre,limite):
    archivo=BASE/nombre
    if archivo.resolve()!=archivo or not archivo.is_file() or archivo.stat().st_size>limite:
        raise FileNotFoundError()
    return archivo.read_bytes()


def progreso():
    try:
        datos=json.loads(leer(".curso/resultados.json",500000))
    except FileNotFoundError:
        datos={}
    for clave,dato in datos.items():
        archivo=ARCHIVOS.get(clave[4:] if clave.startswith("lab-") else "main")
        if archivo and dato.get("huella"):
            try:
                firmas = dato["huella"]
                if isinstance(firmas, dict):
                    dato["cambio"] = any(nombre not in ARCHIVOS or
                                         hashlib.sha256(leer(ARCHIVOS[nombre], 64000)).hexdigest() != firma
                                         for nombre, firma in firmas.items())
                else:
                    dato["cambio"] = hashlib.sha256(leer(archivo,64000)).hexdigest() != firmas
            except FileNotFoundError:
                dato["cambio"]=True
    # main.py evoluciona. Conserva las aprobaciones de entregas previas.
    for clave in ("3.1", "3.2", "3.3", "3"):
        if datos.get(clave, {}).get("practica") != "arranque":
            datos.pop(clave, None)
    for u in range(13):
        pasos = ["0.1", "0"] if u == 0 else [f"{u}.1", f"{u}.2", *([f"{u}.3"] if u >= 3 else []), str(u)]
        posterior = any(k.split(".")[0] in {str(v) for v in range(u+1, 13)} for k in datos)
        for i, clave in enumerate(pasos):
            dato = datos.get(clave, {})
            avanzado = any(k in datos for k in pasos[i+1:])
            if dato.get("ok") and dato.get("cambio") and (posterior or avanzado):
                dato["anterior"] = True
    return datos


def manejador(token,origen):
    class Puente(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def enviar(self,estado,datos):
            cuerpo=json.dumps(datos).encode()
            self.send_response(estado)
            if self.headers.get("Origin")==origen:
                self.send_header("Access-Control-Allow-Origin",origen)
                self.send_header("Vary","Origin")
                self.send_header("Access-Control-Allow-Headers","X-Origami-Token")
                self.send_header("Access-Control-Allow-Methods","GET")
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Type","application/json; charset=utf-8")
            self.send_header("Content-Length",str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

        def permitido(self):
            return (self.headers.get("Host")==f"127.0.0.1:{self.server.server_port}" and
                    self.headers.get("Origin") in (None,origen))

        def do_OPTIONS(self):
            ok=(self.permitido() and self.headers.get("Origin")==origen and
                self.headers.get("Access-Control-Request-Method")=="GET" and
                self.headers.get("Access-Control-Request-Headers","").lower() in ("","x-origami-token"))
            self.enviar(200 if ok else 403,{})

        def do_GET(self):
            if not self.permitido():
                return self.enviar(403,{"error":"Origen no permitido"})
            ruta=urlsplit(self.path).path
            if ruta=="/api/salud":
                return self.enviar(200,dict(origami="servidor-local",api=1,taller=CURSO,token_requerido=True))
            if not secrets.compare_digest(self.headers.get("X-Origami-Token","").encode(),token.encode()):
                return self.enviar(401,{"error":"Código incorrecto"})
            try:
                if ruta=="/api/servidor":
                    return self.enviar(200,dict(curso=CURSO,api=1,piloto=1))
                if ruta=="/api/curso/retos":
                    return self.enviar(200,dict(archivos=ARCHIVOS,retos=["1.1","1.2","1.3","2.1","2.2","2.3","3.1","3.2","3.3","4.1","4.2","4.3","5.1","5.2","5.3","6.1","6.2","6.3","7.1","7.2","7.3","8.1","8.2","8.3","9.1","9.2","9.3","10.1","10.2","10.3","11.1","11.2","11.3","12.1","12.2","12.3"]))
                if ruta=="/api/curso/progreso":
                    return self.enviar(200,progreso())
                if ruta.startswith("/api/curso/codigo/"):
                    nombre=ARCHIVOS.get(ruta.removeprefix("/api/curso/codigo/"))
                    if nombre:
                        return self.enviar(200,dict(archivo=nombre,codigo=leer(nombre,64000).decode("utf8")))
            except (ValueError,OSError,AttributeError):
                return self.enviar(422,{"error":"Revisa el archivo local."})
            self.enviar(404,{})
    return Puente


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--puerto",type=int,default=CONFIG["puerto"])
    parser.add_argument("--origen",default=CONFIG["plataforma_url"])
    parser.add_argument("--nuevo-token",action="store_true")
    parser.add_argument("--abrir",action="store_true")
    args=parser.parse_args()
    origen=args.origen.rstrip("/")
    if not re.fullmatch(r"https?://(?:127\.0\.0\.1|localhost):\d{4,5}|https://[a-z0-9.-]+",origen) or not 1024<=args.puerto<=65535:
        parser.error("Revisa el origen o el puerto.")
    try:
        servidor=ThreadingHTTPServer(("127.0.0.1",args.puerto),BaseHTTPRequestHandler)
    except OSError:
        parser.error("Puerto ocupado. Revisa tu terminal abierta o elige otro con --puerto.")
    token=sesion(args.nuevo_token)
    servidor.RequestHandlerClass=manejador(token,origen)
    codigo=f"{args.puerto}-{token}"
    url=origen+"/?curso=foundations#conectar="+codigo
    print("Python Foundations · Abre el enlace privado y deja esta terminal abierta.\n"+url+
          "\nCódigo para conexión manual · "+codigo+"\nCtrl+C para detener.",flush=True)
    if args.abrir:
        webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()


if __name__=="__main__":
    main()
