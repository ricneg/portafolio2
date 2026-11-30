#!/usr/bin/env python3
"""
Centro multiservicio para el Huawei E5576 (SMS, sensores, alertas, Telegram, API local).

Uso:
    python3 hub.py                 # arranca todos los servicios
    python3 hub.py --probar        # prueba la conexión con el router y sale
    python3 hub.py --config otro.toml
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import logging
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore

import requests
from huawei_lte_api.Client import Client
from huawei_lte_api.Connection import Connection
from huawei_lte_api.enums.client import ResponseEnum
from huawei_lte_api.enums.device import ControlModeEnum
from huawei_lte_api.enums.sms import BoxTypeEnum, StatusEnum, TextModeEnum

BASE = Path(__file__).resolve().parent
log = logging.getLogger("hub")


# ----------------------------------------------------------------------------
# Router
# ----------------------------------------------------------------------------
class Router:
    """Una sola sesión compartida con el router, protegida con un candado.

    El E5576 admite pocas sesiones a la vez, así que todos los servicios
    pasan por aquí. Si la sesión caduca, se reconecta una vez y reintenta.
    """

    def __init__(self, url: str, usuario: str, contrasena: str):
        self.url, self.usuario, self.contrasena = url, usuario, contrasena
        self._lock = threading.RLock()
        self._conn: Connection | None = None
        self._client: Client | None = None

    def _conectar(self) -> Client:
        self._cerrar()
        self._conn = Connection(self.url, username=self.usuario, password=self.contrasena, timeout=15)
        self._client = Client(self._conn)
        log.info("Sesión iniciada con el router %s", self.url)
        return self._client

    def _cerrar(self) -> None:
        if self._conn is not None:
            try:
                self._conn.close()  # cierra sesión (logout) en el router
            except Exception:
                pass
        self._conn = self._client = None

    def llamar(self, fn):
        """Ejecuta fn(client) con reconexión automática."""
        with self._lock:
            for intento in (1, 2):
                try:
                    client = self._client or self._conectar()
                    return fn(client)
                except Exception as e:
                    if intento == 2:
                        raise
                    log.warning("Error con el router (%s). Reconectando...", e)
                    self._cerrar()
                    time.sleep(2)

    def cerrar(self) -> None:
        with self._lock:
            self._cerrar()

    # ---- operaciones de alto nivel -------------------------------------
    def enviar_sms(self, numero: str, texto: str) -> bool:
        # Los emojis no caben bien en SMS: se quitan (los acentos sí se conservan).
        texto = "".join(ch for ch in texto if ord(ch) < 0x2000).strip()
        modo = TextModeEnum.SEVEN_BIT if texto.isascii() else TextModeEnum.UCS2
        r = self.llamar(lambda c: c.sms.send_sms([numero], texto, text_mode=modo))
        return r == ResponseEnum.OK.value

    def sms_nuevos(self) -> list:
        def leer(c: Client):
            return [m for m in c.sms.get_messages(box_type=BoxTypeEnum.LOCAL_INBOX) if m.status == StatusEnum.NEW]
        return self.llamar(leer)

    def marcar_leido(self, index: int) -> None:
        self.llamar(lambda c: c.sms.set_read(index))

    def borrar_sms(self, index: int) -> None:
        self.llamar(lambda c: c.sms.delete_sms(index))

    def ultimos_sms(self, n: int = 5) -> list:
        def leer(c: Client):
            out = []
            for m in c.sms.get_messages(box_type=BoxTypeEnum.LOCAL_INBOX):
                out.append(m)
                if len(out) >= n:
                    break
            return out
        return self.llamar(leer)

    def ussd(self, codigo: str, espera_seg: int = 25) -> str:
        def hacer(c: Client):
            c.ussd.send(codigo)
            limite = time.time() + espera_seg
            while time.time() < limite:
                time.sleep(2)
                try:
                    r = c.ussd.get()
                    contenido = (r or {}).get("content")
                    if contenido:
                        return contenido
                except Exception:
                    pass  # aún no llega la respuesta
            return "(sin respuesta USSD)"
        return self.llamar(hacer)

    def reiniciar(self) -> None:
        self.llamar(lambda c: c.device.set_control(ControlModeEnum.REBOOT))

    def datos_moviles(self, encender: bool) -> None:
        self.llamar(lambda c: c.dial_up.set_mobile_dataswitch(1 if encender else 0))

    def estado(self) -> dict:
        def leer(c: Client):
            senal = c.device.signal() or {}
            status = c.monitoring.status() or {}
            trafico = c.monitoring.traffic_statistics() or {}
            try:
                operador = (c.net.current_plmn() or {}).get("FullName") or ""
            except Exception:
                operador = ""
            return {
                "fecha": dt.datetime.now().isoformat(timespec="seconds"),
                "operador": operador,
                "conectado": status.get("ConnectionStatus") == "901",
                "estado_conexion": status.get("ConnectionStatus"),
                "tipo_red": status.get("CurrentNetworkTypeEx") or status.get("CurrentNetworkType"),
                "barras": _num(status.get("SignalIcon")),
                "rsrp": _num(senal.get("rsrp")),
                "rsrq": _num(senal.get("rsrq")),
                "sinr": _num(senal.get("sinr")),
                "rssi": _num(senal.get("rssi")),
                "banda": senal.get("band"),
                "cell_id": senal.get("cell_id"),
                "pci": senal.get("pci"),
                "bajada_total_mb": _mb(trafico.get("TotalDownload")),
                "subida_total_mb": _mb(trafico.get("TotalUpload")),
                "velocidad_bajada_kbps": _kbps(trafico.get("CurrentDownloadRate")),
                "velocidad_subida_kbps": _kbps(trafico.get("CurrentUploadRate")),
            }
        return self.llamar(leer)


def _num(valor):
    """'-95dBm' -> -95.0 ; None/'' -> None"""
    if valor is None:
        return None
    m = re.search(r"-?\d+(?:\.\d+)?", str(valor))
    return float(m.group()) if m else None


def _mb(valor):
    n = _num(valor)
    return round(n / 1_048_576, 1) if n is not None else None


def _kbps(valor):
    n = _num(valor)  # bytes por segundo
    return round(n * 8 / 1000, 1) if n is not None else None


def resumen_estado(e: dict) -> str:
    calidad = "?"
    if e.get("rsrp") is not None:
        r = e["rsrp"]
        calidad = "excelente" if r >= -80 else "buena" if r >= -90 else "regular" if r >= -100 else "mala"
    return (
        f"📶 {e.get('operador') or 'Operador ?'} | {'conectado' if e.get('conectado') else 'SIN conexión'}\n"
        f"Señal: {calidad} (RSRP {e.get('rsrp')} dBm, SINR {e.get('sinr')} dB, banda {e.get('banda')})\n"
        f"Celda: {e.get('cell_id')} / PCI {e.get('pci')}\n"
        f"Datos usados: ↓{e.get('bajada_total_mb')} MB ↑{e.get('subida_total_mb')} MB"
    )


# ----------------------------------------------------------------------------
# Telegram
# ----------------------------------------------------------------------------
class Telegram:
    def __init__(self, token: str, chat_id: str):
        self.token, self.chat_id = token, str(chat_id)
        self.api = f"https://api.telegram.org/bot{token}"
        self._offset = 0

    def enviar(self, texto: str, chat_id: str | None = None) -> bool:
        try:
            r = requests.post(f"{self.api}/sendMessage",
                              json={"chat_id": chat_id or self.chat_id, "text": texto[:4000]}, timeout=20)
            return r.ok
        except requests.RequestException as e:
            log.warning("No se pudo enviar a Telegram: %s", e)
            return False

    def recibir(self) -> list[tuple[str, str]]:
        """Devuelve [(chat_id, texto)] de mensajes nuevos (long polling 25 s)."""
        try:
            r = requests.get(f"{self.api}/getUpdates",
                             params={"offset": self._offset, "timeout": 25}, timeout=35)
            datos = r.json()
        except (requests.RequestException, ValueError) as e:
            log.debug("getUpdates falló: %s", e)
            time.sleep(5)
            return []
        out = []
        for u in datos.get("result", []):
            self._offset = u["update_id"] + 1
            msg = u.get("message") or {}
            if "text" in msg:
                out.append((str(msg["chat"]["id"]), msg["text"]))
        return out


# ----------------------------------------------------------------------------
# Aplicación
# ----------------------------------------------------------------------------
AYUDA = """Comandos:
estado – señal, operador y datos usados
saldo – consulta de saldo (USSD configurado)
ussd *133# – envía un código USSD
sms 5512345678 Hola – envía un SMS
ultimos – últimos 5 SMS recibidos
datos on | datos off – enciende/apaga los datos móviles
reiniciar – reinicia el router
ayuda – esta lista"""


class Hub:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        r = cfg["router"]
        self.router = Router(r.get("url", "http://192.168.8.1/"), r.get("usuario", "admin"), r["contrasena"])
        t = cfg.get("telegram", {})
        self.telegram = Telegram(t["token"], t["chat_id"]) if t.get("activo") and t.get("token") else None
        self.datos_dir = BASE / "datos"
        self.datos_dir.mkdir(exist_ok=True)
        self._alertas_enviadas: dict[str, float] = {}
        self._parar = threading.Event()

    # ---- notificaciones ------------------------------------------------
    def notificar(self, texto: str, canales: list[str] | None = None) -> None:
        canales = canales or self.cfg.get("alertas", {}).get("canales", ["telegram"])
        if "telegram" in canales and self.telegram:
            self.telegram.enviar(texto)
        if "sms" in canales:
            for n in self.cfg.get("alertas", {}).get("numeros_sms", []):
                try:
                    self.router.enviar_sms(n, texto[:300])
                except Exception as e:
                    log.error("No se pudo mandar SMS de alerta a %s: %s", n, e)
        log.info("Notificación: %s", texto.replace("\n", " | "))

    def alerta_unica(self, clave: str, texto: str) -> None:
        """Evita repetir la misma alerta más de una vez cada X minutos."""
        minutos = self.cfg.get("alertas", {}).get("no_repetir_min", 60)
        ahora = time.time()
        if ahora - self._alertas_enviadas.get(clave, 0) >= minutos * 60:
            self._alertas_enviadas[clave] = ahora
            self.notificar(texto)

    # ---- comandos (compartidos por SMS, Telegram y API) ----------------
    def ejecutar(self, texto: str) -> str:
        partes = texto.strip().split(maxsplit=2)
        if not partes:
            return AYUDA
        cmd = partes[0].lower().lstrip("/")
        try:
            if cmd in ("ayuda", "help", "start"):
                return AYUDA
            if cmd == "estado":
                return resumen_estado(self.router.estado())
            if cmd == "saldo":
                codigo = self.cfg.get("sms", {}).get("ussd_saldo", "*133#")
                return self.router.ussd(codigo)
            if cmd == "ussd" and len(partes) >= 2:
                return self.router.ussd(" ".join(partes[1:]))
            if cmd == "sms" and len(partes) == 3:
                ok = self.router.enviar_sms(partes[1], partes[2])
                return "✅ SMS enviado" if ok else "❌ El router no confirmó el envío"
            if cmd == "ultimos":
                msgs = self.router.ultimos_sms(5)
                return "\n\n".join(f"{m.date_time:%d/%m %H:%M} {m.phone}:\n{m.content}" for m in msgs) or "(sin SMS)"
            if cmd == "datos" and len(partes) >= 2 and partes[1].lower() in ("on", "off"):
                self.router.datos_moviles(partes[1].lower() == "on")
                return f"Datos móviles {'encendidos' if partes[1].lower() == 'on' else 'apagados'}"
            if cmd == "reiniciar":
                self.router.reiniciar()
                self.router.cerrar()
                return "🔄 Reiniciando el router (tarda ~1 min)"
        except Exception as e:
            log.exception("Error ejecutando comando")
            return f"❌ Error: {e}"
        return "Comando no reconocido.\n\n" + AYUDA

    # ---- servicio 1: SMS -------------------------------------------------
    def _autorizado(self, numero: str) -> bool:
        digitos = re.sub(r"\D", "", numero)[-10:]
        return any(re.sub(r"\D", "", n)[-10:] == digitos for n in self.cfg.get("sms", {}).get("numeros_autorizados", []))

    def _registrar_sms(self, m) -> None:
        archivo = self.datos_dir / "sms_recibidos.csv"
        nuevo = not archivo.exists()
        with archivo.open("a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if nuevo:
                w.writerow(["fecha", "numero", "texto"])
            w.writerow([m.date_time.isoformat(), m.phone, m.content])

    def servicio_sms(self) -> None:
        s = self.cfg.get("sms", {})
        cada = s.get("revisar_cada_seg", 15)
        pin = str(s.get("pin_comandos", "")).strip()
        while not self._parar.is_set():
            try:
                for m in self.router.sms_nuevos():
                    log.info("SMS de %s: %s", m.phone, m.content)
                    self._registrar_sms(m)
                    texto = m.content.strip()
                    es_comando = False
                    if self._autorizado(m.phone):
                        if pin and texto.startswith(pin + " "):
                            texto, es_comando = texto[len(pin) + 1:], True
                        elif not pin:
                            es_comando = texto.split(" ")[0].lower() in (
                                "ayuda", "estado", "saldo", "ussd", "sms", "ultimos", "datos", "reiniciar")
                    if es_comando:
                        respuesta = self.ejecutar(texto)
                        self.router.enviar_sms(m.phone, respuesta[:300])
                        if self.telegram:
                            self.telegram.enviar(f"⚙️ Comando por SMS de {m.phone}: {texto}\n→ {respuesta}")
                    else:
                        if self.telegram:
                            self.telegram.enviar(f"✉️ SMS de {m.phone} ({m.date_time:%d/%m %H:%M}):\n{m.content}")
                        for n in s.get("reenviar_a_numeros", []):
                            self.router.enviar_sms(n, f"De {m.phone}: {m.content}"[:300])
                    if s.get("borrar_tras_procesar"):
                        self.router.borrar_sms(m.index)
                    else:
                        self.router.marcar_leido(m.index)
            except Exception as e:
                log.warning("Servicio SMS: %s", e)
            self._parar.wait(cada)

    # ---- servicio 2: sensores --------------------------------------------
    def servicio_sensores(self) -> None:
        s = self.cfg.get("sensores", {})
        cada = s.get("cada_seg", 300)
        archivo = self.datos_dir / "sensores.csv"
        fallos = 0
        while not self._parar.is_set():
            try:
                e = self.router.estado()
                fallos = 0
                nuevo = not archivo.exists()
                with archivo.open("a", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=list(e.keys()))
                    if nuevo:
                        w.writeheader()
                    w.writerow(e)
                if not e["conectado"] and s.get("alerta_sin_internet", True):
                    self.alerta_unica("sin_internet", "⚠️ El router está encendido pero SIN conexión de datos.")
                minimo = s.get("alerta_rsrp_min")
                if minimo is not None and e["rsrp"] is not None and e["rsrp"] < minimo:
                    self.alerta_unica("senal_baja", f"⚠️ Señal baja: RSRP {e['rsrp']} dBm (mínimo {minimo}).")
                limite_mb = s.get("alerta_datos_mb")
                usados = (e["bajada_total_mb"] or 0) + (e["subida_total_mb"] or 0)
                if limite_mb and usados > limite_mb:
                    self.alerta_unica("datos", f"⚠️ Llevas {usados:.0f} MB usados (límite {limite_mb} MB).")
            except Exception as ex:
                fallos += 1
                log.warning("Sensores: no se pudo leer el router (%s)", ex)
                if fallos == 3:
                    # Llega por Telegram solo si la Mac tiene otra salida a internet.
                    self.alerta_unica("router_caido", "🚨 No puedo comunicarme con el router (¿se fue la luz o se colgó?).")
            self._parar.wait(cada)

    # ---- servicio 3: bot de Telegram ---------------------------------------
    def servicio_telegram(self) -> None:
        if not self.telegram:
            return
        self.telegram.enviar("✅ Centro E5576 iniciado. Escribe 'ayuda' para ver comandos.")
        while not self._parar.is_set():
            for chat_id, texto in self.telegram.recibir():
                if chat_id != self.telegram.chat_id:
                    log.warning("Mensaje ignorado de chat no autorizado %s", chat_id)
                    continue
                self.telegram.enviar(self.ejecutar(texto), chat_id)

    # ---- servicio 4: API local (para sensores, ESP32, scripts) ------------
    def servicio_api(self) -> None:
        a = self.cfg.get("api", {})
        if not a.get("activo"):
            return
        hub, token = self, str(a.get("token", ""))

        class Manejador(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                log.debug("API: " + fmt, *args)

            def _responder(self, codigo: int, datos) -> None:
                cuerpo = json.dumps(datos, ensure_ascii=False, default=str).encode()
                self.send_response(codigo)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(cuerpo)))
                self.end_headers()
                self.wfile.write(cuerpo)

            def _token_ok(self) -> bool:
                if not token:
                    return True
                recibido = self.headers.get("X-Token") or ""
                if not recibido and "?" in self.path:
                    recibido = dict(p.split("=", 1) for p in self.path.split("?", 1)[1].split("&") if "=" in p).get("token", "")
                return recibido == token

            def do_GET(self):
                if not self._token_ok():
                    return self._responder(401, {"error": "token inválido"})
                ruta = self.path.split("?")[0]
                try:
                    if ruta == "/estado":
                        return self._responder(200, hub.router.estado())
                    if ruta == "/sms":
                        msgs = hub.router.ultimos_sms(10)
                        return self._responder(200, [
                            {"fecha": m.date_time, "numero": m.phone, "texto": m.content} for m in msgs])
                except Exception as e:
                    return self._responder(502, {"error": str(e)})
                self._responder(404, {"rutas": ["GET /estado", "GET /sms", "POST /sms", "POST /alerta", "POST /sensor"]})

            def do_POST(self):
                if not self._token_ok():
                    return self._responder(401, {"error": "token inválido"})
                try:
                    largo = int(self.headers.get("Content-Length", 0))
                    datos = json.loads(self.rfile.read(largo) or b"{}")
                except ValueError:
                    return self._responder(400, {"error": "JSON inválido"})
                ruta = self.path.split("?")[0]
                try:
                    if ruta == "/sms":
                        ok = hub.router.enviar_sms(str(datos["numero"]), str(datos["texto"]))
                        return self._responder(200 if ok else 502, {"enviado": ok})
                    if ruta == "/alerta":
                        hub.notificar(str(datos["texto"]), datos.get("canales"))
                        return self._responder(200, {"ok": True})
                    if ruta == "/sensor":
                        return self._responder(200, hub.registrar_sensor_externo(datos))
                except KeyError as e:
                    return self._responder(400, {"error": f"falta el campo {e}"})
                except Exception as e:
                    return self._responder(502, {"error": str(e)})
                self._responder(404, {"error": "ruta desconocida"})

        servidor = ThreadingHTTPServer((a.get("host", "127.0.0.1"), int(a.get("puerto", 8765))), Manejador)
        log.info("API local escuchando en http://%s:%s", *servidor.server_address)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        self._parar.wait()
        servidor.shutdown()

    def registrar_sensor_externo(self, datos: dict) -> dict:
        """Guarda la lectura de un sensor externo y avisa si rebasa sus límites.

        JSON esperado: {"sensor": "temperatura_bodega", "valor": 31.5, "min": 5, "max": 30, "unidad": "°C"}
        """
        nombre, valor = str(datos["sensor"]), float(datos["valor"])
        limites = self.cfg.get("sensores_externos", {}).get(nombre, {})
        minimo, maximo = datos.get("min", limites.get("min")), datos.get("max", limites.get("max"))
        unidad = datos.get("unidad", limites.get("unidad", ""))
        archivo = self.datos_dir / "sensores_externos.csv"
        nuevo = not archivo.exists()
        with archivo.open("a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if nuevo:
                w.writerow(["fecha", "sensor", "valor", "unidad"])
            w.writerow([dt.datetime.now().isoformat(timespec="seconds"), nombre, valor, unidad])
        alerta = None
        if minimo is not None and valor < float(minimo):
            alerta = f"🔻 {nombre}: {valor}{unidad} (mínimo {minimo}{unidad})"
        elif maximo is not None and valor > float(maximo):
            alerta = f"🔺 {nombre}: {valor}{unidad} (máximo {maximo}{unidad})"
        if alerta:
            self.alerta_unica(f"sensor_{nombre}", "⚠️ " + alerta)
        return {"guardado": True, "alerta": alerta}

    # ---- arranque ----------------------------------------------------------
    def correr(self) -> None:
        hilos = [threading.Thread(target=f, name=f.__name__, daemon=True) for f in (
            self.servicio_sms, self.servicio_sensores, self.servicio_telegram, self.servicio_api)]
        for h in hilos:
            h.start()
        log.info("Centro E5576 en marcha. Ctrl+C para salir.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            log.info("Deteniendo...")
            self._parar.set()
            self.router.cerrar()


def main() -> int:
    ap = argparse.ArgumentParser(description="Centro multiservicio para Huawei E5576")
    ap.add_argument("--config", default=str(BASE / "config.toml"))
    ap.add_argument("--probar", action="store_true", help="prueba la conexión y muestra el estado")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
    ruta = Path(args.config)
    if not ruta.exists():
        print(f"No existe {ruta}. Copia config.ejemplo.toml a config.toml y edítalo.")
        return 1
    with ruta.open("rb") as f:
        cfg = tomllib.load(f)

    hub = Hub(cfg)
    if args.probar:
        try:
            print(resumen_estado(hub.router.estado()))
            print("\nDatos completos:")
            print(json.dumps(hub.router.estado(), indent=2, ensure_ascii=False))
        finally:
            hub.router.cerrar()
        return 0
    hub.correr()
    return 0


if __name__ == "__main__":
    sys.exit(main())
