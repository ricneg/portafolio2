# Herramientas de señal y proyectos creativos con Huawei E5576-508 y equipos HiLink afines

Nota general: investigación realizada el 30-nov-2026 con ~17 llamadas de búsqueda o lectura. Muchas fuentes son páginas de tiendas o foros. No encontré una ficha técnica oficial de Huawei para el E5576-508. Varias fuentes clave fallaron: docs.cellmapper.net devolvió 403 y el repositorio Daminduharsha11 devolvió 404 al abrirlo.

## 1. Especificaciones del E5576-508: región, bandas y compatibilidad con operadores mexicanos

### Takeaway
El E5576-508 es la variante para América: Norteamérica, Latinoamérica y el Caribe, incluido México. Las tiendas que más se repiten le asignan LTE B2/B4/B5/B7/B8/B25/B28. Esas bandas cubren lo esencial de Telcel (B4, B7, B2), AT&T México (B2, B4, B5, B7) y Altán/Red Compartida (B28). No hay ficha oficial de Huawei que lo confirme y una fuente da otra lista. Hay que verificarlo en el propio equipo (etiqueta o API `/api/net/net-mode-list`).

### Cited Findings
- Alibaba, Newegg y Amazon.ae venden el E5576-508 como "Unlocked 150 Mbps 4G LTE Mobile WiFi for North and South America, Latin America, Caribbean, Venezuela, Mexico" — [Alibaba](https://www.alibaba.com/product-detail/HUAWEI-E5576-508-Unlocked-150Mbps-4G_1600405718401.html); [Newegg](https://www.newegg.com/p/0E6-004R-000R6); [Amazon.ae](https://www.amazon.ae/E5576-508-Unlocked-America-Caribbean-Venezuela/dp/B096WGT9ZH)
- Bandas LTE FDD listadas: B2/B4/B5/B7/B8/B25/B28 (1900/AWS/850/2600/900/1900/700 MHz). 3G UMTS: B2/B4/B5/B8 — [Made-in-China (Jenet)](https://jenet5g.en.made-in-china.com/product/kTjpbmfCgGhM/China-Unlock-Huawei-E5576-4G-Router-Mobile-WiFi-E5576-508-4gaccess-Mobile-Hotspot-Wireless-LTE-Modem-B2-B4-B5-B7-B8-B25-B28.html); [Sincere One Tech](https://sincereonetech.com/products/huawei-e5576-508-4g-pocket-wifi-router/)
- Contradicción: la misma página de Sincere One Tech trae una segunda lista (B1/B3/B5/B7/B8/B20/B28/B40) en "features". Un resumen de búsqueda atribuía a expertotelcel.com la lista B1/B3/B7/B8/B20/B28, pero al abrir esa página no aparecían bandas. Esa lista parece copiada de variantes europeas o asiáticas — [Sincere One Tech](https://sincereonetech.com/products/huawei-e5576-508-4g-pocket-wifi-router/); [Experto Telcel](https://expertotelcel.com/huawei-lte-router-e5576-508/)
- Un subdistribuidor autorizado de Telcel en México anuncia el E5576-508 con "Plan Telcel", aunque sin lista de bandas — [Experto Telcel](https://expertotelcel.com/huawei-lte-router-e5576-508/)
- Otras especificaciones listadas: Wi-Fi 802.11b/g/n, hasta 16 dispositivos, batería de 1500 mAh (~6 h), antenas internas (no menciona conectores externos) — [Sincere One Tech](https://sincereonetech.com/products/huawei-e5576-508-4g-pocket-wifi-router/)
- Un listado aclara que "NO funciona en Sprint, Net10 ni operadores CDMA" — resumen de búsqueda sobre listados de [Newegg](https://www.newegg.com/p/0E6-004R-000R6)/[Alibaba](https://www.alibaba.com/product-detail/HUAWEI-E5576-508-Unlocked-150Mbps-4G_1600405718401.html)
- Bandas LTE en México: B2, B4, B7, B28, B38, B66 — [FrequencyCheck México](https://www.frequencycheck.com/countries/mexico)
- Altán Redes (Red Compartida) opera en B28 (700 MHz APT), red mayorista con el 100% de la banda de 700 MHz — resumen de búsqueda de [FrequencyCheck](https://www.frequencycheck.com/countries/mexico) / [Kimovil MX](https://www.kimovil.com/es/frequency-checker/MX)
- Telcel: LTE en B4 (AWS), B7 (2600) y B66. Otra fuente añade B2, B5 y B28 — [FrequencyCheck Telcel](https://www.frequencycheck.com/carriers/telcel-mexico); [Kimovil MX](https://www.kimovil.com/en/frequency-checker/MX); [imanzanamx](https://imanzanamx.com/celular-importado-usa-funciona-mexico/)
- AT&T México: B2, B4, B5, B7 (y B26 según una fuente). Hay versiones contradictorias sobre si Movistar usa la red de AT&T — [tecnoguias](https://tecnoguias.net/?p=133); [CellMapper North American Networks](https://docs.cellmapper.net/mw/North_American_Networks) (no pude abrirla, 403; dato tomado del resumen de búsqueda)
- La B4 (AWS 1700/2100) se considera "el mínimo no negociable" para Telcel, AT&T y Movistar — [rallynomics](https://rallynomics.com/como-saber-si-un-celular-funciona-en-mexico-bandas-volte-y-homologacion/)
- Artículo de 2018 (antiguo): Telcel y AT&T en B4, Movistar en B2 — [Xataka México](https://www.xataka.com.mx/telecomunicaciones/estas-son-las-bandas-y-frecuencias-en-las-que-trabajan-los-operadores-de-mexico)

### Inferences
- Si la lista B2/B4/B5/B7/B8/B25/B28 es correcta, el -508 encaja bien en México. Tendría la B4 de Telcel y AT&T, la B7 de capacidad y la B28 de Altán, que es la red de Bait y otros OMV. La B66 tiene compatibilidad hacia atrás con la B4 en el enlace de bajada (la B66 es un superconjunto de la B4). Esto es conocimiento general de 3GPP, no está verificado con fuente aquí.
- Si en cambio tuviera la lista "europea" (B1/B3/B20), funcionaría mal en México. Por eso conviene leer la lista real con la API `net-mode-list` o con Hua4GMon antes de comprar o recomendar.
- Bait (Walmart) opera sobre la red de Altán (B28), así que la B28 es la banda decisiva para usar chips Bait. Es conocimiento general y no lo verifiqué con fuente en esta sesión.

### Gaps
- No encontré ficha oficial de Huawei ni certificado IFT o FCC del E5576-508 con sus bandas.
- No encontré reportes de usuarios mexicanos (Reddit o foros) probando el -508 con Telcel, AT&T o Bait.
- No pude confirmar si la B66 de Telcel funciona en el equipo o solo la B4.

## 2. Herramientas de señal: scripts y bookmarklets, eNB/CellMapper, alineación de antena y puertos externos

### Takeaway
Hay un ecosistema maduro de scripts que usan la API web de HiLink (192.168.8.1). Incluye bookmarklets o pegado en consola para fijar banda y ver RSRP/RSRQ/SINR, la app Hua4GMon para alinear antenas (Windows/Android, lista el E5576-320), y la librería Python huawei-lte-api. El E5576 base **no tiene puertos de antena externa** según reseñas. Solo una variante (-325) se anuncia con TS9. Para el -508 no hay confirmación, así que mejorar la señal pasa por ubicación, band lock y elección de celda, o por un mod interno no documentado.

### Cited Findings
- **Bookmarklet B535 (5g.in.ua):** agrega controles de banda y CA a la interfaz en 192.168.8.1 y muestra BAND, SINR, RSRQ y RSRP. Solo está probado en B535-232a. En otros modelos no se garantiza — [5g.in.ua B535](https://5g.in.ua/en/instruktsiia-yak-zberehty-ta-korystuvatys-zakladkoiu-dlia-ruchnoho-vyboru-band-ca-na-huawei-b535-232a/)
- **Bookmarklet "Force 4G band":** cubre B525, B535, B618 y E5186. Solo funciona ejecutado desde la propia interfaz de Huawei. Desde otro sitio o un HTML local lo bloquea CORS — [5g.in.ua Force band](https://5g.in.ua/en/instruktsiia-prymusove-vybir-bands-dlia-4g-routeriv-huawei/)
- Bookmarklet de Phil Gyford para B535: muestra torre, celda y RSRP/RSRQ en las pantallas de administración — [gyford.com](https://www.gyford.com/phil/links/philgyford/5de2986ddb85/)
- **huawei_bandlock.js:** panel flotante en JavaScript que consulta RSRP/RSRQ/SINR y fija bandas. Se pega en la consola (F12) o se usa como bookmarklet — [DeepWiki sulimansharadqa/huawei_band_lock](https://deepwiki.com/sulimansharadqa/huawei_band_lock)
- Guía con snippets de consola que hacen POST a `/api/net/net-mode` para fijar banda e imprimen RSRP y SINR — [GitHub Daminduharsha11](https://github.com/Daminduharsha11/huawei-hilink-band-tower-lock) (el resumen de búsqueda lo muestra, pero al abrirlo dio 404; puede haber sido borrado)
- No encontré ningún script llamado "Miononno". El equivalente más cercano es octave21/huawei-lte (Python, sobre la API de Salamek): fija banda (p. ej. `800+2100`), muestra señal y ancho de banda y el tráfico mensual, para B525s-23a — [GitHub octave21/huawei-lte](https://github.com/octave21/huawei-lte)
- **Hua4GMon:** monitor de alineación de antena para routers Huawei LTE/5G. Ofrece RSRP/SINR/RSRQ/RSSI en vivo con pico de sesión y "Δ al pico", un "sensor de estacionamiento" sonoro y un modo "techo". Muestra operador, banda, EARFCN, Cell ID, PCI, **eNodeB**, TAC y CA. Registra cambios de celda y una tabla de mejores celdas. El band lock lee, escribe, verifica y permite restaurar. También cambia de antena (int/ext), reconecta datos sin reiniciar y exporta a CSV. Hay .exe portátil para Windows y APK para Android 7–16. Licencia MIT, usa huawei-lte-api 2.x. **Lista como compatibles el E5576-320, E5577Cs-321, E5573s-320, E3372, B310s-22 y B315s-22**, entre otros — [GitHub Sp0Xik/Hua4GMon](https://github.com/Sp0Xik/Hua4GMon) (hay un fork en [Yaniel375/Hua4GMon](https://github.com/Yaniel375/Hua4GMon))
- **huawei-lte-api** (Salamek, Python, LGPL-3.0): la librería base de casi todo el ecosistema. Mantenida, con el último push en abril de 2025 — [PyPI huawei-lte-api](https://pypi.org/project/huawei-lte-api); [ecosyste.ms Salamek](https://awesome.ecosyste.ms/projects/github.com%2Fsalamek%2Fhuawei-lte-api). También existe un port en TypeScript: [Salamek/huawei-lte-api-ts](https://github.com/Salamek/huawei-lte-api-ts)
- Alternativa por AT commands: en módems tipo stick se usa `AT^SYSCFGEX` con una máscara hexadecimal de bits por banda — [GL-iNet forum](https://forum.gl-inet.com/t/band-12-with-proto-3g/5346)
- Antenas: una reseña del E5576-320 menciona la falta de conectores de antena. Un test alemán del "E5576 Mobile WiFi 3s" critica que no tenga conexión para antena celular externa y señala que el Wi-Fi es solo 2.4 GHz, con alcance de "una pared" — [ISPreview](https://www.ispreview.co.uk/talk/threads/huawei-4g-mifi-e5576-320-review.36280/); [4gltemall test](https://www.4gltemall.com/blog/huawei-e5576-mobile-wifi-3s-test/)
- Contradicción: Sincere One Tech dice que el E5576-325 incluye puertos TS9 y un blog de 2014 menciona un puerto externo — [Sincere One Tech E5576-325](https://sincereonetech.com/news/huawei-e5576-325-4g-mobile-hotspot/); [blog 2014](https://rayazmuthalif.wordpress.com/2014/08/24/huawei-e5576-portable-4g-lte-mifi-hotspot-router/)
- El PDF de descripción de producto del E5576-320 solo lista antenas internas — [Huawei E5576-320 Product Description](https://gzhls.at/blob/ldb/7/f/6/c/da3ffb379f9191c17d3a5d317bfbcd441c11.pdf)
- Los hermanos E5577 y E5573 sí tienen dos puertos TS-9 bajo una tapita. Con una antena MIMO 2×2 un usuario reporta ~70/30 Mbps — [4gltemall E5577](https://www.4gltemall.com/blog/tag/huawei-e5577/)
- La página de producto del -508 de Sincere One Tech habla de "antenas LTE/WCDMA y Wi-Fi integradas", sin conectores externos — [Sincere One Tech](https://sincereonetech.com/products/huawei-e5576-508-4g-pocket-wifi-router/)

### Inferences
- **Cálculo de eNB para CellMapper:** en LTE el Cell ID de 28 bits (ECI) = eNB ID × 256 + sector. Así, eNB = floor(CellID/256) y sector = CellID mod 256. Con eso se busca la torre en cellmapper.net para orientar el equipo o una antena hacia ella. Es conocimiento estándar de 3GPP; no pude abrir la documentación de CellMapper (403) para citarlo. Hua4GMon ya muestra el eNodeB calculado.
- Para el E5576-508 sin TS9, la "alineación de antena" consiste en mover el equipo (ventana, altura, orientación) mientras se mira el RSRP/SINR en vivo con Hua4GMon o un bookmarklet. Para un usuario doméstico en México es práctico y gratis.
- El band lock es útil en México, por ejemplo para forzar la B28 de Altán si la señal es débil en interiores, o la B7 o B4 de Telcel para tener más velocidad cerca de la torre. Los bookmarklets dependen del modelo y del firmware. Hua4GMon (con restauración) es la opción más segura para principiantes.
- Para tener antena externa conviene comprar un E5577 o E5573 (con TS9) o un B310/B315 (con SMA). Abrir un E5576 para soldar un pigtail queda sin documentación y anula la garantía.

### Gaps
- No encontré ningún desmontaje del E5576 que muestre conectores U.FL o pads internos. Un resumen automático afirmaba lo contrario sin fuente, y lo descarté.
- No hallé el script "Miononno" ni proyectos llamados "huawei-signal" o "lteSignal" con esos nombres exactos.
- No confirmé si el firmware del E5576-508 expone `/api/net/net-mode` con band lock. En algunos MiFi la API lo acepta pero la interfaz web no lo muestra.

## 3. Mapeo, wardriving y registro de cobertura (Grafana/InfluxDB/Prometheus)

### Takeaway
Para monitoreo doméstico existe un camino listo: exporter Prometheus + dashboard de Grafana, o la integración nativa de Home Assistant. Para wardriving celular con GPS no hay un proyecto específico para HiLink. Hay piezas (CSV GPS+celda, bases de celdas offline) que se combinan con huawei-lte-api.

### Cited Findings
- **bmoczulski/huawei_lte_exporter:** exporter de Prometheus (Docker) con métricas como RSSI y SINR. Apunta a B310, B315, B525 y B535 y remite a huawei-lte-api para la lista completa — [GitHub](https://github.com/bmoczulski/huawei_lte_exporter)
- **Dashboard Grafana 25133 "Huawei LTE Router":** muestra señal, tráfico, info de celda y uptime, pensado para ese exporter — [Grafana Labs](https://grafana.com/grafana/dashboards/25133-huawei-lte-router/)
- Dashboard "LTE Monitor" (23495) — [Grafana Labs](https://grafana.com/grafana/dashboards/23495-lte-monitor/)
- Exporter específico para el E3372 — [GitHub pisethmk/huawei-e3372-exporter](https://github.com/pisethmk/huawei-e3372-exporter). Otro exporter en Python, aún "work in progress" — [herbetom/huawei-lte-exporter](https://awesome.ecosyste.ms/projects/github.com%2Fherbetom%2Fhuawei-lte-exporter)
- **Home Assistant huawei_lte:** expone sensores de RSRQ, RSRP, RSSI y SINR (RSRP y SINR activos por defecto), además de tráfico, batería y conteo de SMS. Incluye switches de datos móviles y Wi-Fi invitados, botones de reinicio, notificación por SMS y device tracker. Advierte que el modo autenticado puede chocar con el uso simultáneo de la web del router — [Home Assistant docs](https://www.home-assistant.io/integrations/huawei_lte)
- Plantilla de CSV para registro GPS + celda (tiempo GPS, lat/lon, altitud, satélites, tecnología, cell ID, señal) — [Gist tomasinouk](https://gist.github.com/tomasinouk/a2f43cd0aee5a5a22200)
- `dngl` (npm) registra LAC y cell ID desde dongles Huawei (E173/E220) — [npm dngl](https://npmjs.com/package/dngl)
- wardriver_rev3: una base de datos de torres en la SD permite ubicarse sin GPS — [GitHub JosephHewitt/wardriver_rev3](https://github.com/JosephHewitt/wardriver_rev3)
- Hua4GMon guarda un historial de cambios de celda, una tabla de "mejores celdas" y exporta CSV — [GitHub Sp0Xik/Hua4GMon](https://github.com/Sp0Xik/Hua4GMon)

### Inferences
- Proyecto factible para el usuario: una Raspberry Pi (o una PC encendida) consulta cada 30–60 s `/api/device/signal` y `/api/net/current-plmn` con huawei-lte-api. Guarda en InfluxDB o Prometheus y grafica con Grafana. Así se documentan caídas de señal por hora o clima y se ve si conviene cambiar de operador (Telcel frente a Bait/Altán).
- Para "mapear" desde el coche se combina el E5576 (batería propia) con el GPS de un teléfono (gpsd o una app que registre GPX) y se cruzan por timestamp. No hay un proyecto listo y el esfuerzo es medio.

### Gaps
- No encontré ningún exportador directo a CellMapper. CellMapper toma datos de su app Android, no de módems.
- No encontré proyectos de wardriving que usen específicamente HiLink o E5576.

## 4. Proyectos creativos e inusuales, con su viabilidad para un hogar en México

### Takeaway
Los usos más documentados y prácticos son estos: alertas por SMS desde Home Assistant, failover de internet (OpenWrt/MikroTik) con un stick HiLink, pasarela SMS casera con la API y monitoreo de señal. El resto (solar off-grid, RV, alarmas o cámaras de respaldo, escuelas rurales) son aplicaciones directas del mismo patrón: un router 4G con batería más su API. Encontré pocas fuentes específicas del E5576 para ellos.

### Cited Findings
- **Notificaciones SMS en Home Assistant:** se configura el servicio `notify.huawei_lte` y se usa en automatizaciones, por ejemplo una alarma que envía un SMS. Un usuario resolvió un fallo poniendo el número entre comillas simples — [HA Community howto](https://community.home-assistant.io/t/huawei-lte-notification-sms-howto/156048); [HA Community: Adding notification](https://community.home-assistant.io/t/adding-notification-to-huawei-lte-router/70950)
- Lectura de SMS entrantes en HA con huawei_lte + AppDaemon (probado en un E8372) — [HA Community: Read SMS](https://community.home-assistant.io/t/read-sms-from-huawei-router/517094/3)
- Integración SMS de HA vía Gammu: el E3372 figura como módem que funciona, pero la nota dice que los módems Huawei/ZTE no aplican en HA OS/Container/Supervised. La redacción es ambigua — [HA SMS](https://home-assistant.io/integrations/sms)
- **Pasarela SMS:** MikroTik envía SMS mediante la API del E3372. Algunos usuarios necesitaron flashear firmware y leer los SMS recibidos es menos fiable — [MikroTik forum](https://forum.mikrotik.com/t/send-sms-messages-via-huawei-lte-modem-api-tested-with-e3372/143316?page=2). Hay librerías en Go ([kenshaw/hilink](https://github.com/kenshaw/hilink)) y en PHP ([michalkortas/sms-gate-api](https://packagist.org/packages/michalkortas/sms-gate-api), que requiere firmware HiLink)
- Wiki con endpoints y campos XML de la API HiLink — [pearlxcore/Huawei-Router-Tool wiki](https://github.com/pearlxcore/Huawei-Router-Tool/wiki)
- **Failover activado por SMS en OpenWrt** (hilo "Fallback wan with SMS trigger") — [OpenWrt forum](https://forum.openwrt.org/t/fallback-wan-with-sms-trigger/127590.md)
- **Failover/multi-WAN:** el mwan3 oficial de OpenWrt ya no se recomienda porque depende de iptables, y existe un port a nftables no oficial — [OpenWrt mwan3](https://openwrt.org/docs/guide-user/network/wan/multiwan/mwan3). El modo HiLink presenta una interfaz Ethernet con doble NAT y el modo stick evita el doble NAT pero requiere flashear — [OpenWrt forum](https://forum.openwrt.org/viewtopic.php?id=73880); [Gist mark-stopka (firmware 21.x vs 22.x)](https://gist.github.com/mark-stopka/590e403559cf59b44758062481c179d9). Hay un reporte de un fallo al combinar hotspot y mwan3 en GL.iNet — [OpenWrt forum cellular mwan3](https://forum.openwrt.org/t/cellular-mwan3-multi-wan/159776)
- **Control remoto:** Home Assistant puede apagar o encender los datos móviles y el Wi-Fi de invitados y reiniciar el equipo, lo que sirve para control parental simple (cortar datos por horario) — [Home Assistant docs](https://www.home-assistant.io/integrations/huawei_lte)
- **Vans/RV:** hay una guía de un sitio de camperización sobre routers Huawei — [explorevan.uk](https://www.explorevan.uk/huawei.html)
- **Ubicación sin GPS con celdas:** una base de torres offline permite estimar la posición — [wardriver_rev3](https://github.com/JosephHewitt/wardriver_rev3)

### Inferences (viabilidad para un usuario doméstico en México)
- **Alta viabilidad:** (a) monitorear la señal y elegir el mejor sitio en casa con Hua4GMon; (b) Home Assistant con sensores de señal y alertas SMS ("se fue la luz", "puerta abierta"), ya que el E5576 tiene batería y sigue funcionando durante apagones; (c) internet de respaldo para cámaras o alarma conectándolo por Wi-Fi como segundo WAN de un router con failover; (d) cortar datos por horario desde HA como control parental básico.
- **Viabilidad media:** pasarela SMS casera (enviar funciona mejor que recibir), registro en Grafana/InfluxDB con una Raspberry Pi y mapear la cobertura en coche cruzando con GPS del teléfono.
- **Pi-hole o AdGuard:** el E5576 no ejecuta software propio. La vía es poner Pi-hole en una Pi y apuntar los clientes a ese DNS. Esto es una inferencia: no encontré fuentes de que el E5576 permita cambiar el DNS del DHCP, y conviene verificarlo en su interfaz.
- **Solar off-grid y escuelas rurales:** en zonas con solo Altán, la B28 del -508 (si se confirma) es clave. Con 1500 mAh y Wi-Fi de 2.4 GHz con alcance corto y máximo de 16 usuarios, sirve para un aula pequeña o un monitor remoto de baja potencia, no para una escuela completa. Para eso conviene más un B310/B315 con antena externa.
- **"Uplink tipo Starlink" o mesh:** no tiene sentido técnico como enlace troncal. Como mucho, es un WAN secundario conectado a un router mesh por Wi-Fi o USB.
- **Uso solo como fuente de energía USB:** no encontré fuentes.

### Gaps
- No encontré proyectos documentados (Hackaday, Reddit) con el E5576 concretamente en solar off-grid, alarmas, RV en México o escuelas rurales latinoamericanas.
- No verifiqué si el E5576 admite tethering USB (RNDIS) para usarlo como WAN cableado de un router OpenWrt. Es común en MiFi Huawei, pero no lo confirmé con fuente.
- No encontré discusiones relevantes en r/mexico ni en foros mexicanos.
