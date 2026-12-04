"""Envía muchos intentos de login fallidos AL MISMO TIEMPO contra tu propia aplicación local.
Uso (con la aplicación corriendo y una cuenta de prueba):
    python prueba_concurrencia_login.py usuario_prueba [intentos] [url_base]
Solo usa la biblioteca estándar. No la apuntes a ningún sistema que no sea el tuyo."""
import http.cookiejar
import re
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request

usuario = sys.argv[1]
intentos = int(sys.argv[2]) if len(sys.argv) > 2 else 40
base = sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:5000"
if not base.startswith(("http://127.0.0.1", "http://localhost")):
    sys.exit("Esta prueba solo se ejecuta contra localhost.")

respuestas, candado, salida = [], threading.Lock(), threading.Barrier(intentos)


def intento(n):
    abridor = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    html = abridor.open(base + "/login").read().decode()
    token = re.search(r'csrf_token" value="(\w+)"', html).group(1)
    datos = urllib.parse.urlencode(
        {"username": usuario, "password": f"incorrecta-{n}", "csrf_token": token}
    ).encode()
    salida.wait()  # todos los hilos envían a la vez
    try:
        estado = abridor.open(base + "/login", datos).status
    except urllib.error.HTTPError as error:
        estado = error.code
    with candado:
        respuestas.append(estado)


hilos = [threading.Thread(target=intento, args=(i,)) for i in range(intentos)]
[h.start() for h in hilos]
[h.join() for h in hilos]
print(f"Intentos enviados: {len(respuestas)} | códigos HTTP: {sorted(set(respuestas))}")
print("Ahora revisa la base de datos: tabla users (failed_attempts, locked_until) y audit_log.")
