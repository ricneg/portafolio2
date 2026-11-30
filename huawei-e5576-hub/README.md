# Centro multiservicio para Huawei E5576 (macOS)

Convierte tu Huawei Mobile WiFi E5576 en un centro de **SMS, sensores y alertas**, manejado desde tu Mac y desde Telegram.

| Servicio | Qué hace |
|---|---|
| **SMS** | Guarda cada SMS que llega, lo reenvía a Telegram (y si quieres, a otros números) y responde comandos de números autorizados |
| **Sensores del router** | Cada 5 min guarda la señal (RSRP, SINR, banda, celda), el operador y el consumo en `datos/sensores.csv`. Avisa si se cae el internet, si la señal es mala o si te pasas de los MB |
| **Bot de Telegram** | Le escribes `estado`, `saldo`, `sms 55… texto`, `ultimos`, `datos off`, `reiniciar`… |
| **API local** | Otros aparatos (ESP32, scripts, Atajos de iPhone/Mac) mandan SMS, alertas o lecturas de sensores por HTTP |

> Probado con un router simulado. Con un E5576 real todavía no se ha probado. La librería [huawei-lte-api](https://github.com/Salamek/huawei-lte-api) dice que funciona con el E5576-320. El -508 usa el mismo sistema (HiLink), así que debería funcionar.

## 1. Conexión de la Mac al E5576

Conecta la Mac **por Wi-Fi a la red del E5576**. macOS no siempre reconoce estos equipos por USB sin driver. Deja el E5576 enchufado a un cargador de **5 V y al menos 1 A**. Para comprobarlo, abre `http://192.168.8.1` en el navegador y entra con tu contraseña.

Para que el programa corra todo el tiempo, la Mac no debe dormirse. Ve a **Ajustes del Sistema → Batería/Energía** y activa "Evitar suspensión automática cuando la pantalla está apagada". Otra opción es usar `caffeinate`.

## 2. Instalación

```bash
cd huawei-e5576-hub
./instalar_mac.sh
open -e config.toml        # pon la contraseña del router y tu bot de Telegram
./venv/bin/python hub.py --probar
```

`--probar` muestra la señal y el operador. Si eso funciona, arranca el programa completo:

```bash
./venv/bin/python hub.py
```

Para dejarlo **siempre encendido**, que arranque solo al iniciar sesión y se reinicie si falla:

```bash
./instalar_mac.sh --siempre
tail -f datos/hub.log
```

Para quitarlo: `./instalar_mac.sh --quitar`.

## 3. Crear el bot de Telegram (2 minutos)

1. En Telegram busca **@BotFather**, escribe `/newbot` y copia el *token*.
2. Escríbele "hola" a tu bot nuevo.
3. Abre `https://api.telegram.org/bot<TOKEN>/getUpdates` y copia el número de `"chat":{"id": …}`.
4. Pega ambos en `[telegram]` de `config.toml`.

Solo ese chat puede dar órdenes al bot.

## 4. Comandos (por Telegram o por SMS)

| Comando | Resultado |
|---|---|
| `estado` | Señal, operador, banda y datos usados |
| `saldo` | Envía el USSD de `ussd_saldo` (Telcel `*133#`) y te dice la respuesta |
| `ussd *111#` | Cualquier código USSD |
| `sms 5512345678 Llego en 10` | Manda un SMS desde el chip del E5576 |
| `ultimos` | Últimos 5 SMS recibidos |
| `datos on` / `datos off` | Enciende o apaga los datos móviles |
| `reiniciar` | Reinicia el router |

**Por SMS**, solo obedece a los números de `numeros_autorizados`. Si pones `pin_comandos = "4821"`, el SMS debe empezar con el PIN: `4821 reiniciar`. Es buena idea, porque un número de teléfono se puede falsificar.

## 5. API local para sensores y otros aparatos

Todas las peticiones llevan el encabezado `X-Token` con el token de `config.toml`.

```bash
# Estado del router
curl -H "X-Token: TU_TOKEN" http://127.0.0.1:8765/estado

# Enviar un SMS
curl -X POST -H "X-Token: TU_TOKEN" -H "Content-Type: application/json" \
     -d '{"numero":"5512345678","texto":"Hola desde la Mac"}' http://127.0.0.1:8765/sms

# Mandar una alerta (por los canales de [alertas], o los que indiques)
curl -X POST -H "X-Token: TU_TOKEN" -H "Content-Type: application/json" \
     -d '{"texto":"Se terminó el respaldo","canales":["telegram","sms"]}' http://127.0.0.1:8765/alerta

# Lectura de un sensor externo (si rebasa min/max, te avisa)
curl -X POST -H "X-Token: TU_TOKEN" -H "Content-Type: application/json" \
     -d '{"sensor":"temperatura_cuarto","valor":33.5,"unidad":"°C"}' http://127.0.0.1:8765/sensor
```

Para que un **ESP32** u otro aparato de la red mande datos, cambia `host = "0.0.0.0"` en `[api]`. En `ejemplos/esp32_sensor.ino` hay un ejemplo con sensor de temperatura y de puerta.

Los Atajos de iPhone y Mac también sirven: usa la acción "Obtener contenido de URL" con método POST.

## 6. Archivos que genera (`datos/`)

- `sms_recibidos.csv`: todos los SMS que llegaron.
- `sensores.csv`: historial de señal y consumo. Ábrelo en Numbers o Excel para graficar.
- `sensores_externos.csv`: lecturas de tus sensores.
- `hub.log`: registro cuando corre en segundo plano.

## Limitaciones a tener en cuenta

- **Sin batería**, si se va la luz se apagan el E5576 y las alertas. Para avisos durante apagones conéctalo a un power bank o a un UPS.
- Si el router se cuelga, la alerta "no puedo comunicarme con el router" solo llega a Telegram si la Mac tiene **otra** salida a internet.
- Mientras el programa está conectado, la página `192.168.8.1` puede pedir que inicies sesión otra vez. Es normal: el equipo admite pocas sesiones a la vez.
- Si el E5576 se desconecta más o menos cada 24 h (le pasa a algunos usuarios), usa el comando `reiniciar` o un enchufe inteligente que lo reinicie a diario.
- La memoria de SMS del router es limitada. Si se llena, activa `borrar_tras_procesar = true`; el historial queda en el CSV.
