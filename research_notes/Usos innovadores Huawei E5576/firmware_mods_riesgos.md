# Comunidad de modding/firmware del Huawei E5576 (Balong): panorama y riesgos

> Notas de investigación (noviembre de 2026). Es un panorama de lo que existe, no una guía paso a paso. A propósito no se incluyen procedimientos para cambiar el IMEI. Las fuentes comunitarias (GitHub, foros) predominan; Huawei no publica documentación de estos temas.

## 1. Chipset y variantes de hardware del E5576 (incluido -508)

### Takeaway
La documentación comunitaria clasifica el E5576 en la generación Balong Hi6921 / V7R11, la misma de E5573, E5577, E3372h y E8372. Es un router LTE Cat 4 con Wi‑Fi de 2,4 GHz y batería de 1500 mAh. No encontré bandas oficiales del -508. Las variantes con sufijo corresponden a regiones u operadores distintos.

### Cited Findings
- La tabla "Balong series" de Huawei-LTE-routers-mods coloca el E5576 bajo "Balong Hi6921 V7R11 (previous)" como router LTE Cat 4, Wi‑Fi 2,4 GHz y 1500 mAh. En el mismo grupo están E3372h, E5573, E5575, E5577, E5578, E5770, E5771, E8372 y E8378. La generación "actual" de 4G es V7R22 (Hi6932: E5785, E5885). — [Huawei-LTE-routers-mods: balong_series.md](https://github.com/Huawei-LTE-routers-mods/README/blob/master/balong_series.md)
- Equivalencias de chips de esa misma tabla: V711 (V7R11) = Hi6921; V7R2 = Hi6930; V7R22 = Hi6932; V7R5 = Hi6950. La propia página se contradice: en otra tabla llama "Hi6931" a V7R22. — [balong_series.md](https://github.com/Huawei-LTE-routers-mods/README/blob/master/balong_series.md)
- En la generación V7R11, 128 MB de RAM y 128 MB de NAND (dato de la wiki comunitaria, según el resumen del buscador). — [balong_series.md](https://github.com/Huawei-LTE-routers-mods/README/blob/master/balong_series.md)
- Las release notes oficiales de un hermano, el E5573s-320 (firmware 21.180.x), nombran "Hi6921 V7R11M" como baseline. Esto confirma que la nomenclatura aparece en la documentación de Huawei. — [Scribd: E5573s-320 Release Notes](https://www.scribd.com/document/815742916/E5573s)
- Bandas del E5576-320 según la descripción de producto: LTE FDD B1/B3/B7/B8/B20/B28 y TDD B38 (variante europea). — [Resultados de búsqueda: comx-computers / ficha E5576](https://www.comx-computers.co.za/Huawei-E5576-specifications-245499.htm)
- Bandas del E5576-606 según un minorista sudafricano: "LTE Band 1/3/40" y "UMTS Band 1/8". El texto mezcla frecuencias (900 MHz no corresponde a B1/B3/B40), así que conviene tomarlo con cautela. — [comx-computers.co.za](https://www.comx-computers.co.za/Huawei-E5576-specifications-245499.htm)
- Variantes y regiones según un vendedor comercial de códigos (fuente no neutral): -230a (Orange/Vodafone, Europa), -320 (Vodafone/EE, Europa/UK), -322 y -325 (Europa), -508 (Airtel/MTN, África), -606 (Surfline/Spectranet, África Occidental), -855 (Zain/STC, Medio Oriente), -856 (Medio Oriente/Asia) y -321 ("global", reciente). — [TechUnlockHub](https://techunlockhub.com/unlocking-huawei-e5576-e5576-320-e5576-322-e5576-325-e5576-508-e5576-606-e5576-855-e5576-856-with-unlock-code/)
- DeviceAtlas tiene una ficha del "E5576-508", pero el chipset, el año y otras capacidades requieren login. — [DeviceAtlas E5576-508](https://deviceatlas.com/device-data/devices/huawei/e5576-508/57044984)
- El -856 existe al menos en Filipinas (Globe). — [PHCorner: Globe E5576-856 unlock](https://phcorner.org/threads/huawei-e5576-856-unlock.865629/)

### Inferences
- Como el E5576 comparte la generación V7R11 con E5573/E5577/E3372h, en principio le aplican las herramientas y modificaciones de esa familia. En la práctica, el soporte depende de que exista firmware y usbloader para el sufijo y la versión concretos.
- La asignación -508 → África (Airtel/MTN) procede de un vendedor y no está verificada de forma independiente. Habría que confirmarla con la etiqueta del equipo o con documentación del operador.

### Gaps
- No encontré la lista oficial de bandas del E5576-508 ni de -322/-325. DeviceAtlas la tiene tras registro y la ficha oficial de Huawei no apareció.
- No pude confirmar si las unidades fabricadas en los últimos años (por ejemplo, -321 o -508 recientes) siguen usando Hi6921 o migraron a otra plataforma. El manual de servicio en manualmachine.com devolvió 403.

## 2. Herramientas y repositorios (forth32, Huawei-LTE-routers-mods, etc.)

### Takeaway
El ecosistema gira en torno a las herramientas de forth32 (balong-usbdload, balongflash, qhuaweiflash) y a la organización Huawei-LTE-routers-mods (ValdikSS, rust3028, ilya-fedin). Esta última mantiene una "kitchen" para construir firmware modificado con ADB/Telnet root, TTL, VPN, Entware y otras funciones. La recuperación de emergencia se hace por usbloader con el punto de prueba (boot pin) puenteado.

### Cited Findings
- **balong-usbdload (forth32):** cargador USB de emergencia para módems y routers Huawei Balong V2R7, V7R11 y V7R22. Carga un `usbloader.bin` por el puerto serie de emergencia, que aparece cuando el firmware está dañado o cuando se puentea el boot pin a masa. Los loaders originales borran la NAND, incluida la NVRAM con IMEI, número de serie y calibración de radio. Las versiones parcheadas "usblsafe" desactivan ese borrado. El README advierte: "This utility can make your device unbootable!" El repo no responde preguntas sobre ubicación del boot pin ni sobre archivos loader. — [GitHub forth32/balong-usbdload](https://github.com/forth32/balong-usbdload)
- En el FAQ del E3372 en 4PDA se usa Balong USB Downloader / balong-usbdload y se advierte contra el usbloader "de fábrica" por el borrado de flash. En el hilo del B525 se explica que balong-usbdload parchea el loader para quitar el código que borra la flash. — [4PDA FAQ E3372](https://4pda.to/forum/index.php?showtopic=1007632&st=60); [4PDA B525](https://4pda.to/forum/index.php?showtopic=800482&st=280)
- Un mantenedor de la herramienta USB-loader incluye el E5576 en el grupo V7R11 junto a E3372h, E8372h, E5573, B310 y B315s (según el resumen del buscador). — [DeepWiki: USB Loader Files (fork depau)](https://deepwiki.com/depau-forks/balong-usbdload/6.1-usb-loader-files)
- En Hovatek, un usuario pidió un usbloader para el E5576-606 y el administrador remitió al GitHub de forth32. En PHCorner se indica que el Balong USB Loader necesita el loader .bin propio del modelo, no el firmware completo. — [Hovatek thread 17512 p.2](https://www.hovatek.com/forum/thread-17512-page-2.html); [PHCorner](https://phcorner.org/threads/huawei-e5576-856-unlock.865629/)
- En XDA se sugiere preguntar en la sección del E5577 de 4PDA o a rust3028 (autor de Balong USB Downloader para Windows) y a forth32 (herramienta original para Linux). — [XDA: Unlock Huawei Modems and Routers Free](https://forum.xda-developers.com/t/unlock-huawei-modems-and-routers-free.3134187/page-46)
- **Huawei-LTE-routers-mods:** su firmware modificado para Hi6920/Hi6921/Hi6930 ofrece ADB y Telnet como root, acceso completo a comandos AT, cambio de IMEI, alteración de TTL IPv4 / hop limit IPv6, IPv6 en red móvil, web UI multilingüe con menú de selección de bandas GSM/UMTS/LTE, menú OLED extendido, anticensura (zapret), DNS over TLS (stubby), bloqueo de anuncios por DNS, TUN/TAP, OpenVPN, Entware, EXT4/swap, busybox e iptables completos. Autores: ValdikSS, rust3028, ilya-fedin. — [Huawei-LTE-routers-mods/README](https://github.com/Huawei-LTE-routers-mods/README)
- **huawei_balong_modfw_kitchen:** el script `build.sh` porta los mods a un firmware original de las familias V7R1, V7R2 y V7R11. Funciones: ADB/Telnet, IPv6, busybox/iptables, utilidad "atc" para AT, script "ttl", script "imei", tpws/anticensura, stubby, adblock, ítems de NVRAM desbloqueados, parche de AT^DATALOCK, carga de módulos de kernel sin firmar (21.333+), OpenVPN, curl, instalador de Entware y eliminación del log de conexiones para alargar la vida de la flash. Requiere desempaquetar con balongflash. Al consultarlo tenía 35 commits, 76 estrellas y 25 forks. — [GitHub huawei_balong_modfw_kitchen](https://github.com/Huawei-LTE-routers-mods/huawei_balong_modfw_kitchen)
- **huawei_oled_hijack:** proyecto de menú OLED ampliado (relevante para modelos con pantalla; el E5576 no tiene, según la tabla comunitaria). — [Huawei-LTE-routers-mods/README](https://github.com/Huawei-LTE-routers-mods/README); [balong_series.md](https://github.com/Huawei-LTE-routers-mods/README/blob/master/balong_series.md)
- **Datalock:** el firmware nuevo de V7R11 exige un "código datalock/flash" para reflashear. Una guía de la comunidad lo evita con qhuaweiflash (forth32) y una utilidad de firma que, según la propia página, incluye claves filtradas de Huawei. Cita E5770, E3372h, E5573 y E5577; no menciona el E5576. — [how_to_flash_balong_v7r11_without_datalock_code.md](https://github.com/Huawei-LTE-routers-mods/README/blob/master/how_to_flash_balong_v7r11_without_datalock_code.md)
- **Telnet/ADB de serie en equipos hermanos:** un write-up del B525s-23a (otra plataforma Huawei) afirma que incluso el firmware stock tenía telnet con root abierto en el puerto 23 y adbd activo. No es el E5576, pero muestra el tipo de superficie expuesta. — [GitHub surfaceflinger/b525s-23a](https://github.com/surfaceflinger/b525s-23a)
- kenshaw/hilink tiene notas sobre la instalación de firmware modificado en dispositivos Huawei HiLink y advierte que se use el firmware correcto para cada dispositivo. — [GitHub kenshaw/hilink](https://github.com/kenshaw/hilink)

### Inferences
- Mods con potencial innovador para el E5576 (por pertenecer a V7R11): OpenVPN en el propio equipo vía TUN/TAP, Entware (gestor de paquetes que permite instalar más software), DNS cifrado y adblock, anticensura con zapret/tpws, selección de bandas desde la web UI e IPv6. No encontré un mod WireGuard específico documentado.
- La pieza crítica para recuperar el equipo es el usbloader parcheado ("safe"). Con el loader original de Huawei, una recuperación puede borrar la NVRAM, es decir, la calibración RF y los identificadores, y dejar el equipo inutilizable de forma práctica.

### Gaps
- No pude abrir directamente los hilos de 4PDA dedicados al E5576 (las búsquedas no los devolvieron). La popularidad relativa de cada mod en 4PDA, GSMForum o Reddit queda sin cuantificar.
- No verifiqué de forma independiente los repos balongflash, balong-nvtool ni "Huawei Modem Flasher". Solo aparecen citados de forma indirecta (balongflash en la kitchen, qhuaweiflash en la guía de datalock).
- No encontré confirmación de que exista firmware modificado probado específicamente para el E5576-508, ni de mods como "funcionar sin batería" o gráficos de señal propios del E5576.
- No encontré hilos de Reddit relevantes sobre TTL en el E5576.

## 3. Riesgos (brick, recuperabilidad)

### Takeaway
El riesgo principal es perder la NVRAM (IMEI, número de serie, calibración) o dejar el equipo sin arrancar. La recuperación es posible con el punto de prueba más un usbloader parcheado, pero exige abrir el equipo, encontrar el pad correcto y disponer del loader adecuado. El firmware nuevo con datalock y el bloqueo de downgrade hacen todo más difícil.

### Cited Findings
- El loader original borra la NAND, incluida la NVRAM; balong-usbdload puede dejar el equipo "unbootable". — [forth32/balong-usbdload](https://github.com/forth32/balong-usbdload)
- Un usuario de XDA reportó que, al flashear la 21.180, el proceso se colgó con error 21 y el dispositivo quedó brickeado. — [XDA page 65](https://xdaforums.com/t/unlock-huawei-modems-and-routers-free.3134187/page-65) (según resumen del buscador)
- En Hovatek se señala que los modelos nuevos con versiones de firmware más altas "ya no aceptan bootshot / flashing USBloader". — [Hovatek thread 26818](https://www.hovatek.com/forum/thread-26818.html) (según resumen del buscador)
- En el E5573 (hermano V7R11), con firmware por encima de la serie 316 "desmontar es la única solución" para desbloquear. — [XDA page 46](https://forum.xda-developers.com/t/unlock-huawei-modems-and-routers-free.3134187/page-46)
- Hay unidades E5576 bloqueadas con una contraseña de 16 caracteres para las que el foro no ofrece solución. — [Hovatek printthread 37130](https://www.hovatek.com/forum/printthread.php?tid=37130)
- La guía de datalock depende de claves de firma filtradas de Huawei, lo que añade riesgo legal y de seguridad. — [how_to_flash_balong_v7r11_without_datalock_code.md](https://github.com/Huawei-LTE-routers-mods/README/blob/master/how_to_flash_balong_v7r11_without_datalock_code.md)

### Inferences
- Matriz de riesgo aproximada (inferida de las fuentes):
  - Ajustes en la web UI, como la selección de bandas: riesgo bajo.
  - Flasheo de firmware oficial de otro operador: riesgo medio.
  - Firmware modificado o desbloqueo de datalock: riesgo medio‑alto.
  - Recuperación por punto de prueba con un loader incorrecto o sin parchear: riesgo alto de pérdida de NVRAM.
- Activar ADB/Telnet root sin contraseña en un hotspot que comparte Wi‑Fi amplía la superficie de ataque. Es una advertencia general derivada del caso del B525.
- Para un E5576 barato puede no compensar el riesgo: un desbloqueo oficial del operador o un dispositivo libre de fábrica evita todo lo anterior.

### Gaps
- No hay datos cuantitativos de tasas de brick. Las ubicaciones de los puntos de prueba del E5576 no se documentaron aquí, a propósito y porque las fuentes no las dan.

## 4. Desbloqueo de SIM (oficial vs. calculadoras de códigos)

### Takeaway
Hay calculadoras comunitarias para los algoritmos antiguos (v1–v4/v201), pero las fuentes no se ponen de acuerdo sobre si sirven para el E5576. Un vendedor comercial afirma que el E5576 usa "V5" y que v1–v4 no funcionan, mientras que en foros antiguos se habla de bajar a firmware 21.180 para que funcionen los códigos v4. La vía oficial (solicitarlo al operador) es la de menor riesgo.

### Cited Findings
- TechUnlockHub, vendedor de códigos de pago, afirma que el E5576 usa "Algorithm Version 5", un código de 16 caracteres derivado del IMEI, y que los códigos v1–v4 no funcionan. Promete un "100% success rate" y un desbloqueo "permanente". Son afirmaciones comerciales sin verificar. — [TechUnlockHub](https://techunlockhub.com/unlocking-huawei-e5576-e5576-320-e5576-322-e5576-325-e5576-508-e5576-606-e5576-855-e5576-856-with-unlock-code/)
- En XDA se recomienda bajar a firmware 21.180.xx.xx para que funcionen los códigos v4 (resumen del buscador). Contrasta con el caso de brick citado en la sección 3. — [XDA page 65](https://xdaforums.com/t/unlock-huawei-modems-and-routers-free.3134187/page-65)
- Hovatek mantiene un hilo con firmwares desbloqueados para MiFi con algoritmo V4 que no requieren desmontar el equipo. — [Hovatek thread 26818](https://www.hovatek.com/forum/thread-26818.html)
- Hay calculadoras "V4 gratuitas" en blogs de calidad dudosa. — [freeunlockighuawei2015.blogspot.com](http://freeunlockighuawei2015.blogspot.com/); [a-zgsm.com](https://a-zgsm.com/tipsntricks/printthread.php?tid=2262)
- El firmware modificado de Huawei-LTE-routers-mods incluye un documento sobre dispositivos "permalocked". — [Huawei-LTE-routers-mods/README](https://github.com/Huawei-LTE-routers-mods/README)

### Inferences
- Riesgos del desbloqueo: los contadores de intentos (un "permalock" tras varios códigos erróneos) son el motivo de que exista la documentación sobre "permalocked"; el brick al hacer downgrade; los vendedores fraudulentos (Hovatek advierte que no se pague a personas no autorizadas); y la exposición del IMEI a terceros.

### Gaps
- No pude confirmar con una fuente técnica neutral cuál es el algoritmo de bloqueo real de cada sufijo y versión de firmware del E5576. Tampoco encontré el número exacto de intentos antes del permalock en este modelo.

## 5. Situación legal (IMEI, TTL, desbloqueo)

### Takeaway
Cambiar el IMEI es delito en el Reino Unido (hasta 5 años de prisión) y está fuertemente regulado en México, donde el IFT gestiona la lista negra de equipos. Aquí solo se constata que esa función existe en algunos firmwares modificados y que es ilegal; no se documenta cómo hacerlo. Modificar el TTL para ocultar el tethering suele violar los términos de servicio del operador, aunque no hallé fuentes legales específicas al respecto.

### Cited Findings
- Reino Unido, Mobile Telephones (Re-programming) Act 2002, s.1: es delito cambiar o interferir con el identificador único (IMEI). La pena es de hasta 5 años de prisión por acusación formal (on indictment) o 6 meses por vía sumaria. Están exentos el fabricante o quien actúe con su consentimiento escrito. La s.2 penaliza poseer o suministrar equipos para reprogramación no autorizada, y la Violent Crime Reduction Act 2006 amplió el alcance. — [legislation.gov.uk: Act 2002](https://www.legislation.gov.uk/ukpga/2002/31/section/1/notes); [VCRA 2006 s.62](https://www.legislation.gov.uk/ukpga/2006/38/section/62/notes/data.htm)
- México: el IFT emitió la Disposición Técnica IFT-011-2017 sobre especificaciones del IMEI y el no bloqueo de equipos, y gestiona la consulta de la lista negra de IMEI. — [IFT DT IFT-011-2017](https://www.ift.org.mx/sites/default/files/dt_ift-011-2017_parte1_dof_20170427.pdf); [IFT: Las 10 del IMEI](https://www.ift.org.mx/sites/default/files/las_10_del_imei.pdf)
- Existe un mercado negro de alteración de IMEI en México (reportaje periodístico). — [Xataka México](https://www.xataka.com.mx/celulares-y-smartphones/500-pesos-pudimos-usar-celular-reporte-robo-ift-asi-mercado-negro-imei-mexico/amp)
- La guía de datalock usa claves de firma filtradas de Huawei. — [how_to_flash_balong_v7r11_without_datalock_code.md](https://github.com/Huawei-LTE-routers-mods/README/blob/master/how_to_flash_balong_v7r11_without_datalock_code.md)

### Inferences
- El desbloqueo de SIM de un equipo propio y pagado suele ser legal, y en algunos países el operador está obligado a ofrecerlo. El contexto mexicano de "no bloqueo" en la IFT-011-2017 apunta en esa dirección, pero no lo verifiqué en detalle.
- El uso de claves de firma filtradas podría plantear problemas de propiedad intelectual o de elusión de medidas técnicas según la jurisdicción. Es una inferencia sin fuente legal concreta.

### Gaps
- No encontré el artículo penal concreto que tipifica la alteración del IMEI en México tras la reforma del marco de telecomunicaciones de 2025, ni normativa de la UE específica (las leyes varían por país miembro).
- No encontré cláusulas de ToS de operadores concretos sobre la modificación del TTL.
