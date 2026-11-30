// Ejemplo: ESP32 con sensor de temperatura (DS18B20) y de puerta (reed switch)
// que reporta al centro E5576 por Wi-Fi. El ESP32 se conecta al Wi-Fi del E5576.
//
// En config.toml pon:  [api] host = "0.0.0.0"   (para aceptar aparatos de la red)
// y averigua la IP de tu Mac en la red del E5576 (Ajustes > Wi-Fi > Detalles).

#include <WiFi.h>
#include <HTTPClient.h>
#include <OneWire.h>
#include <DallasTemperature.h>

const char* WIFI_NOMBRE = "NOMBRE_WIFI_E5576";
const char* WIFI_CLAVE  = "CLAVE_WIFI";
const char* CENTRO      = "http://192.168.8.100:8765/sensor";   // IP de tu Mac
const char* TOKEN       = "el-mismo-token-de-config.toml";

const int PIN_TEMP = 4;     // DS18B20
const int PIN_PUERTA = 13;  // reed switch a GND (LOW = cerrada)

OneWire bus(PIN_TEMP);
DallasTemperature sensores(&bus);

void enviar(const char* sensor, float valor, const char* unidad) {
  if (WiFi.status() != WL_CONNECTED) return;
  HTTPClient http;
  http.begin(CENTRO);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Token", TOKEN);
  String json = String("{\"sensor\":\"") + sensor + "\",\"valor\":" + valor +
                ",\"unidad\":\"" + unidad + "\"}";
  int codigo = http.POST(json);
  Serial.printf("%s=%.2f -> HTTP %d\n", sensor, valor, codigo);
  http.end();
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_PUERTA, INPUT_PULLUP);
  sensores.begin();
  WiFi.begin(WIFI_NOMBRE, WIFI_CLAVE);
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print("."); }
}

int puertaAnterior = -1;
unsigned long ultimaTemp = 0;

void loop() {
  int puerta = digitalRead(PIN_PUERTA) == HIGH ? 1 : 0;   // 1 = abierta
  if (puerta != puertaAnterior) {                          // avisa al momento
    enviar("puerta_entrada", puerta, "");
    puertaAnterior = puerta;
  }
  if (millis() - ultimaTemp > 5UL * 60 * 1000 || ultimaTemp == 0) {  // cada 5 min
    sensores.requestTemperatures();
    enviar("temperatura_cuarto", sensores.getTempCByIndex(0), "°C");
    ultimaTemp = millis();
  }
  delay(200);
}
