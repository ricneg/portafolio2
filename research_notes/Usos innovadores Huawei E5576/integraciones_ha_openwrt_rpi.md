# Integraciones del Huawei E5576 (E5576-508, HiLink) con Home Assistant, OpenWrt, Raspberry Pi, failover, VPN e IoT (instalación fija, alimentado por USB sin batería)

Nota general: casi todas las fuentes encontradas se refieren a la variante E5576-320 (o a modelos hermanos E5573/E5577). No encontré ninguna fuente que mencione explícitamente la E5576-508. Las variantes de la familia comparten plataforma (HiLink/Balong), pero el firmware y las bandas difieren, así que la extrapolación a la -508 es una inferencia. Investigación hecha en noviembre de 2026.

## 1. Home Assistant: integración "Huawei LTE"

### Takeaway
La integración oficial `huawei_lte` usa la librería `huawei-lte-api`, que lista la **E5576-320** como dispositivo probado. Lo más probable es que la E5576-508 funcione igual, aunque no hay confirmación directa. Ofrece sensores de señal y tráfico, notificaciones por SMS, botón de reinicio, switch de datos móviles y device tracker. Los problemas conocidos son de sesión y autenticación con la interfaz web, y fallos tras reinicios.

### Cited Findings
- La documentación de HA no lista modelos. Dice que la integración probablemente funciona con los dispositivos que la librería huawei-lte-api reporta como funcionales, y que no funciona con los que esa librería marca como no funcionales. — [HA docs Huawei LTE](https://www.home-assistant.io/integrations/huawei_lte/)
- La lista "Tested on" del README de huawei-lte-api (sección "3G/LTE Routers") incluye Huawei E5576-320, E5577Cs-321 y E5573s-320. En "Will NOT work on" solo figuran B2368-22 y B593s-22. Añade "(probably will work for other Huawei LTE devices too)". — [README huawei-lte-api (GitHub)](https://raw.githubusercontent.com/Salamek/huawei-lte-api/master/README.md); [PyPI huawei-lte-api](https://pypi.org/project/huawei-lte-api)
- Plataformas y entidades que ofrece la integración:
  - device tracker de clientes conectados
  - sensores de dispositivo, red, señal, contador de SMS, tráfico y batería
  - switches de datos móviles y de Wi-Fi invitados
  - binary sensors de conexión móvil, conexión Wi-Fi y memoria de SMS llena
  - notify por SMS
  - botones de "clear traffic statistics" y "restart"
  - select de modo de red preferido

  Fuente: [HA docs](https://www.home-assistant.io/integrations/huawei_lte/)
- Por defecto solo vienen habilitados el sensor de IP WAN, los sensores RSRQ/RSRP/RSSI/SINR, los switches de datos y Wi-Fi invitados, el binary sensor de conexión móvil y el device tracker. El resto hay que activarlo a mano. — [HA docs](https://www.home-assistant.io/integrations/huawei_lte/)
- Acciones disponibles: `huawei_lte.suspend_integration` (cierra la sesión en el router) y `huawei_lte.resume_integration`. — [HA docs](https://www.home-assistant.io/integrations/huawei_lte/)
- Limitación documentada: en modo autenticado, la integración puede interferir con el acceso a la web del router desde un navegador, y al revés. Las funciones dependen del modelo y del firmware. — [HA docs](https://www.home-assistant.io/integrations/huawei_lte/)
- Configuración:
  - URL tipo `http://192.168.X.1`
  - usuario normalmente `admin`, o vacío si funciona
  - autenticación obligatoria en la configuración inicial
  - descubrimiento automático vía SSDP si el router tiene UPnP activo
  - opciones: destinatarios SMS por defecto (se recomienda formato E.164), seguimiento de clientes cableados y modo no autenticado

  Fuente: [HA docs](https://www.home-assistant.io/integrations/huawei_lte/)
- Problema reportado por la comunidad (con un B715s, no con el E5576): la integración falla cada vez que se reinicia HA o el router, y el único arreglo que encontró el usuario fue borrarla y volver a añadirla. — [community.home-assistant.io: Huawei LTE integration fails](https://community.home-assistant.io/t/huawei-lte-integration-fails/469491)
- Regresión histórica: el modo sin autenticación dejó de funcionar en Core 2021.5.0. — [community.home-assistant.io](https://community.home-assistant.io/t/core-2021-5-0-huawei-lte-stopped-working-without-authentication/305776)
- Regresión histórica: los device trackers dejaron de funcionar tras reiniciar en 2021.8 (ya corregido). — [GitHub core #54243](https://github.com/home-assistant/core/issues/54243)
- Otro hilo comunitario (B535) cuenta que el router no estaba en la lista de probados ni se reconocía automáticamente, pero la configuración manual acabó funcionando. — [community.home-assistant.io/t/huawei-lte/722589](https://community.home-assistant.io/t/huawei-lte/722589)

### Inferences
- Pasos prácticos sugeridos:
  1. Fijar el E5576 en HiLink con una IP de LAN que no choque con la red de casa.
  2. Añadir la integración con la IP y la contraseña de admin.
  3. Habilitar a mano los sensores de tráfico y SMS que interesen.
  4. Usar `notify.<nombre>` para alertas por SMS (por ejemplo, un corte de luz detectado por otro sensor).
  5. Usar el botón restart en una automatización tipo watchdog, combinado con el binary sensor de conexión móvil.
- Como la integración mantiene una sesión, conviene llamar a `suspend_integration` antes de entrar en la web del router, o usar otro usuario si el firmware lo permite.
- El sensor de batería no tiene sentido sin batería y puede dar valores erróneos.

### Gaps
- No encontré ningún informe de usuario de HA con la E5576-508 en concreto.
- No encontré issues de GitHub que mencionen "E5576" (la búsqueda por GraphQL de GitHub estaba bloqueada en este entorno; solo revisé resultados de búsqueda web).

## 2. OpenWrt: USB (RNDIS/cdc_ether/NCM), Wi-Fi cliente y mwan3

### Takeaway
Hay informes de que el E5576-320 funciona por USB en OpenWrt como "usb ether" si se instala el kmod correcto. Un caso de "bucle de modeswitch" en 21.02 resultó ser un driver equivocado. El wiki de OpenWrt documenta los paquetes y la configuración de RNDIS, CDC-ECM y NCM. mwan3 sirve para hacer failover, pero hay quejas con los módems HiLink: cuelgues del USB, vuelta lenta o inexistente a la WAN principal y WireGuard durante el failover.

### Cited Findings
- Un usuario con E5576-320 (hardware CL1E5576M_A02, software 11.0.2.2) tiene 4G funcionando por USB como "usb ether" tras instalar "a number of kmods from the wiki". También pregunta cómo desactivar el chequeo de batería; los comandos AT del 5573 no le funcionaron y no hubo respuestas. — [forum.openwrt.org: Anyone using one of the latest Huawei E5576-320?](https://forum.openwrt.org/t/anyone-using-one-of-the-latest-huawei-e5576-320/125049)
- Caso del E5576-320 en OpenWrt 21.02.0-rc3:
  - Era estable en modo "Android", pero en modo cdc-ether el hotplug/modeswitch entraba en bucle.
  - Probar con un hub USB 3.0 y con la batería cargada no cambió nada.
  - El autor concluyó que era "error 40/PEBKAC": "Once I installed the right kmod-usb-net driver, it worked".
  - El ticket relacionado se titula "kmod-usb-net-huawei-cdc-ncm: USB modprobe support for Huawei E5576-320 CDC".
  - Un comentarista señala que usb-modeswitch ya no está disponible en la mayoría de arquitecturas.

  Fuente: [forum.openwrt.org: USB modprobe problems in 21.02.0-rc3](https://forum.openwrt.org/t/usb-modprobe-problems-in-21-02-0-rc3/99825)
- Wiki RNDIS de OpenWrt:
  - Instalar `kmod-usb-net-rndis` (`opkg update && opkg install kmod-usb-net-rndis`).
  - Instalar `usb-modeswitch` solo si hace falta.
  - Comprobar en `dmesg` que aparece `usb0`.
  - Asignar el dispositivo a la interfaz `wan` con `proto dhcp`, o crear una interfaz nueva en la zona de firewall "wan".
  - Advertencia: la subred LAN de OpenWrt debe ser distinta de la del módem (por ejemplo, cambiar la LAN a 192.168.10.1 si el módem usa 192.168.1.1).
  - Si la autoconexión está desactivada o hay PIN, hay que usar la web del módem.
  - El código fuente de rndis_host dice "USE OF RNDIS IS STRONGLY DISCOURAGED" y recomienda CDC Ethernet o EEM.

  Fuente: [OpenWrt wiki: Use RNDIS USB Dongle for WAN connection](https://openwrt.org/docs/guide-user/network/wan/wwan/ethernetoverusb_rndis)
- Guías hermanas del wiki: CDC-ECM (`kmod-usb-net-cdc-ether`), CDC-NCM, y QMI/MBIM. — [OpenWrt wiki CDC-ECM](https://openwrt.org/docs/guide-user/network/wan/wwan/ethernetoverusb_cdc); [OpenWrt wiki QMI/MBIM](https://openwrt.org/docs/guide-user/network/wan/wwan/ltedongle)
- Failover con mwan3: el wiki documenta interfaces primaria y de respaldo por niveles (métricas) y un ejemplo de dual-WAN. — [OpenWrt wiki mwan3](https://openwrt.org/docs/guide-user/network/wan/multiwan/mwan3); [Dual WAN example](https://openwrt.org/docs/guide-user/routing/examples/dual-wan)
- Un artículo práctico sobre módems Huawei E3372h HiLink como respaldo dice que son estables y baratos, pero a veces el subsistema USB del router se colgaba. El autor tuvo que escribir un watchdog aparte de mwan3. — [habr.com/en/articles/443196](https://habr.com/en/articles/443196)
- Problemas de mwan3 reportados en el foro:
  - No vuelve a la WAN principal hasta que se para el LTE. — [forum.openwrt.org: mwan3 not reverting back to main WAN](https://forum.openwrt.org/t/mwan3-not-reverting-back-to-main-wan/75099)
  - Con un E3372h, el cambio tardó unos 15 minutos y WireGuard no conectaba durante el failover. — [forum.openwrt.org: Mwan3 - failover - LTE](https://forum.openwrt.org/t/mwan3-failover-lte/125366)

### Inferences
- Pasos para la E5576 por USB en OpenWrt:
  1. Mirar con `dmesg` o `lsusb -t` qué driver pide (rndis_host, cdc_ether o cdc_ncm).
  2. Instalar `kmod-usb-net-rndis`, `kmod-usb-net-cdc-ether` o `kmod-usb-net-cdc-ncm` / `kmod-usb-net-huawei-cdc-ncm` según corresponda.
  3. Crear la interfaz `wwan` con DHCP sobre `usb0`/`eth1` en la zona wan.
  4. Cambiar la LAN de OpenWrt para evitar el choque con 192.168.8.x, la IP típica de HiLink.
  5. Configurar mwan3 con métrica mayor para el LTE y `track_ip` hacia IPs públicas.
  6. Añadir un watchdog que reinicie el puerto USB o el módem (vía API HiLink) si deja de responder.
- La alternativa por Wi-Fi (OpenWrt como cliente WWAN del hotspot, con travelmate) evita los problemas de drivers USB, pero el E5576 tendría que alimentarse por separado. El hilo de 21.02 menciona que el usuario recurrió temporalmente a Wi-Fi.

### Gaps
- No encontré hilos de OpenWrt sobre la E5576-508 ni que confirmen su USB PID y modo exactos.
- No verifiqué fuentes específicas de travelmate con el E5576. El wiki de travelmate no se consultó y la página del wiki de OpenWrt está protegida por Anubis, así que la leí con export raw.

## 3. Raspberry Pi / Linux: tethering USB, usb_modeswitch, NetworkManager, hotspot y CGNAT

### Takeaway
En modo HiLink, el MiFi se presenta como una interfaz Ethernet USB (plug and play con NetworkManager y DHCP). Si aparece en modo serie o almacenamiento, hace falta usb_modeswitch. Para acceder en remoto a pesar del CGNAT del operador, la vía estándar son VPN mesh o túneles salientes (Tailscale/WireGuard, túnel inverso por VPS, Cloudflare Tunnel), sin abrir puertos.

### Cited Findings
- Una guía para Raspberry Pi dice que el modo HiLink es plug and play sin configuración (el más probado es el E3372h). Para los dispositivos en modo módem, la guía usa ModemManager con NetworkManager y usb-modeswitch. — [raspberry.tips: Using a USB Mobile Dongle with the Raspberry Pi](https://raspberry.tips/en/?p=9429)
- Algunos Huawei solo exponen la interfaz Ethernet después de que actúe usb_modeswitch. — [Arch mailing list](https://lists.archlinux.org/archives/list/arch-general@lists.archlinux.org/message/NYIVTO37QWGEFBFKWCOYGY2CQBYDQ2IU)
- En un router GL.iNet, un E5576 no funcionaba por USB porque "does not work in HiLink mode". La recomendación fue pedir al vendedor cómo pasarlo a HiLink (el título del hilo dice E5776, posible errata). — [forum.gl-inet.com](https://forum.gl-inet.com/t/huawei-e5776-mifi-not-connected-properly/8902/6)
- Caso similar con un E5885: el tethering USB no funcionaba en GL.iNet. Se recomendó comprobar HiLink, porque "In ttyUSB mode the router may not be compatible". — [forum.gl-inet.com: USB tethering from Huawei Hotspot does not work](https://forum.gl-inet.com/t/usb-tethering-from-huawei-hotspot-does-not-work/30961)
- Puente HiLink a Ethernet con una Pi (servidor DHCP en eth0 y NAT desde el dongle). — [cnblogs: Raspberry Pi - Huawei HiLink E3256 to ethernet](https://cnblogs.com/jins-note/p/9513113.html)
- CGNAT: un usuario con un router 4G cuyo operador no da IP pública planea una Raspberry con Tailscale como solución. — [forum.tailscale.com: Router 4G and raspberry tailscale](https://forum.tailscale.com/t/router-4g-and-raspberry-tailscale/5569)
- CGNAT: Jeff Geerling describe SSH y HTTP hacia una Pi detrás de CG-NAT mediante un túnel a un VPS. — [jeffgeerling.com](https://www.jeffgeerling.com/blog/2022/ssh-and-http-raspberry-pi-behind-cg-nat/)
- Cámaras: se recomienda una VPN mesh (Tailscale/WireGuard) o un subnet router hacia la VLAN de cámaras, en vez de redirigir puertos de las cámaras. — [hometechops.com](https://hometechops.com/cameras/view-cameras-remotely-without-cloud)
- Hilos de pfSense y Tailscale con CGNAT. — [forum.tailscale.com](https://forum.tailscale.com/t/pfsense-t-mobile-home-internet-cgnat-and-tailscale/5506); [forum.netgate.com](https://forum.netgate.com/topic/184552/is-remote-access-behind-cgnat-possible)

### Inferences
- Receta para usar la Pi como hotspot con el E5576 como uplink:
  1. Conectar el E5576 por USB y comprobar con `ip link` que aparece `usb0` o `eth1`, normalmente con una IP DHCP 192.168.8.x.
  2. Con NetworkManager, la conexión cableada se crea automáticamente.
  3. Crear el hotspot en wlan0 con `nmcli dev wifi hotspot` (o hostapd y dnsmasq) con NAT hacia `usb0`.
  4. Para acceso remoto, instalar Tailscale en la Pi (`--advertise-routes` para la LAN de cámaras) o cloudflared.
- La E5576 añade doble NAT (192.168.8.x) sobre el CGNAT del operador, lo que hace inviable el port forwarding. Las soluciones salientes son obligatorias.
- No he citado una fuente específica para Cloudflare Tunnel ni ZeroTier con Huawei. Funcionan con conexiones salientes por diseño, pero eso es conocimiento general.

### Gaps
- No encontré guías específicas de Raspberry Pi con la E5576.
- No encontré el USB PID de la -508 ni si requiere usb_modeswitch en kernels recientes.

## 4. Funcionamiento sin batería alimentado por USB

### Takeaway
No hay confirmación fiable de que la E5576 arranque sin batería solo con USB. En la familia (E5577, E5573) los informes son mixtos: algunas unidades no encienden sin batería, y en otras hace falta un comando AT/NV (`AT^NVWREX=50364...`) o un cargador potente (5 V y al menos 1 A). Además, hay un problema documentado de pérdida de conexión cada 24 h en uso 24/7.

### Cited Findings
- Huawei E5577: un propietario dice que la unidad no enciende sin la batería puesta, aunque tenga alimentación USB. — [digitec.ch Q&A E5577cs-321](https://www.digitec.ch/en/s1/questionandanswer/can-i-use-the-modem-at-home-without-a-battery-only-with-micro-usb-because-of-overheating-thanks-chri-149590)
- Guía de Hovatek para el E5573:
  - Con DC Unlocker, enviar `AT^NVWREX=50364,0,4,01 00 00 00`. Puede requerir antes `AT^DATALOCK` o un firmware modificado.
  - Después, el equipo enciende solo al conectarlo al cargador. Para revertir: `...00 00 00 00`.
  - Confirmado en E5573s-606, E5573cs-322 y E5573cs-933. Un usuario lo consiguió con E5577s-932; con E5573s-320 dio error.
  - Recomienda un cargador de 5 V y 1 A. Un puerto USB de PC "not sufficient to power both the internet and wifi", y los reinicios constantes indican falta de potencia.

  Fuente: [hovatek.com thread-32528](https://www.hovatek.com/forum/thread-32528.html)
- Otro usuario soldó un cable USB a los pines de la batería (+ y −) porque la fuente no bastaba, y funcionó. — [hovatek.com printthread 38775](https://www.hovatek.com/forum/printthread.php?tid=38775)
- En OpenWrt, un usuario del E5576-320 pide un método para desactivar el chequeo de batería. Los comandos AT del 5573 no le funcionaron y no hubo solución. — [forum.openwrt.org](https://forum.openwrt.org/t/anyone-using-one-of-the-latest-huawei-e5576-320/125049)
- E5576 en uso 24/7 para monitorización remota: pierde la conexión al cabo de unas 24 h y solo se recupera reiniciando. El moderador de O2 sugirió un temporizador de enchufe, y el usuario respondió que con la batería puesta un corte de corriente no fuerza el reinicio. No hubo respuesta de Huawei. — [hilfe.o2online.de](https://hilfe.o2online.de/gadgets-zubehoer-smartwatches-mehr-30/huawei-e5576-und-internet-to-go-keine-internetverbindung-nach-24-stunden-562399)
- Batería de 1500 mAh, unas 6 h de uso según el fabricante, citado por un comercio. — [refurbed.de](https://www.refurbed.de/p/huawei-e5576/)
- Caso análogo de otra marca: el TP-Link M7350 en general no funciona sin batería, aunque un usuario sí lo usa así. — [community.tp-link.com](https://community.tp-link.com/en/home/forum/topic/235228)

### Inferences
- Para la E5576-508 hay que probarlo en la práctica. Si no arranca sin batería, hay tres opciones:
  - Probar el ajuste NV 50364, con riesgo y sin confirmación en la E5576.
  - Dejar la batería puesta, con riesgo de que se hinche si está siempre cargando.
  - Usar un "dummy battery" o eliminador de batería alimentado a unos 3,7–4,2 V, una práctica conocida pero sin fuente aquí.
- Sin batería, un corte de luz equivale a un reinicio completo. Eso puede ayudar con el bug de las 24 h, porque un enchufe temporizado o un relé de HA sí forzaría el reinicio, y ayuda a que vuelva a encender sola tras un apagón, si el equipo arranca con alimentación.
- Una alternativa sin hardware es el botón "restart" de la integración de HA o la API HiLink programada.

### Gaps
- No encontré ninguna fuente que confirme ni descarte el arranque sin batería ni el encendido automático tras un corte en la E5576 (ninguna variante).
- Tampoco encontré mediciones de consumo de la E5576.

## 5. Proyectos IoT / sitios remotos (cámaras, estaciones meteorológicas, solar)

### Takeaway
Las fuentes muestran sobre todo patrones genéricos: un MiFi o router 4G Huawei como uplink, más una Pi o un NVR, con VPN mesh para salvar el CGNAT y watchdogs de reinicio. No encontré proyectos documentados que usen específicamente la E5576.

### Cited Findings
- E5576 usado 24/7 para "remote monitoring and control" (Fernüberwachung) con el problema de desconexión cada 24 h. — [hilfe.o2online.de](https://hilfe.o2online.de/gadgets-zubehoer-smartwatches-mehr-30/huawei-e5576-und-internet-to-go-keine-internetverbindung-nach-24-stunden-562399)
- Cámaras remotas detrás de 4G con una Pi y Tailscale. — [forum.tailscale.com](https://forum.tailscale.com/t/router-4g-and-raspberry-tailscale/5569); [hometechops.com](https://hometechops.com/cameras/view-cameras-remotely-without-cloud)
- Gammu (SMS) en Docker para HA, como alternativa basada en módem serie. — [GitHub thijsputman/home-assistant-config GAMMU.md](https://github.com/thijsputman/home-assistant-config/blob/main/docs/GAMMU.md)

### Inferences
- En instalaciones solares, el requisito de al menos 1 A a 5 V (dato del E5573) y los reinicios por falta de potencia aconsejan un regulador DC-DC de 5 V y 2 A y una gestión de reinicio por relé.

### Gaps
- No encontré proyectos concretos (blogs o GitHub) de estaciones meteorológicas o cámaras solares con la E5576. Haría falta buscar más en Reddit y Hackaday.

## 6. pfSense / OPNsense / MikroTik

### Takeaway
pfSense documenta el E5573 como dispositivo Ethernet que necesita usb_modeswitch, que hay que volver a ejecutar cada vez que se reconecta. MikroTik RouterOS reconoció un E5573 como interfaz `lte1` con un cliente DHCP. No hay documentación específica de la E5576 en ninguno de los dos.

### Cited Findings
- pfSense, Known Working 3G/4G Modems:
  - El Huawei E5573 funciona como dispositivo Ethernet con `usb_modeswitch -v 12d1 -p 1505 -c /usr/local/share/usb_modeswitch/12d1:1505`.
  - Hay que repetir el comando en cada desconexión y reconexión, y deshabilitar y rehabilitar la interfaz.
  - usb_modeswitch se instala por shell con `pkg install usb_modeswitch`, con la advertencia "should not be used on a production firewall".

  Fuente: [docs.netgate.com](https://docs.netgate.com/pfsense/en/latest/cellular/known-working-3g-4g-modems.html)
- MikroTik:
  - El E5573 se probó en un RB751U-2HnD con RouterOS 6.41rc52 y funciona como interfaz LTE (`lte1`) con DHCP client y una regla NAT.
  - Vuelve solo tras cortes de luz.
  - A veces hay que deshabilitar y habilitar `lte1`.

  Fuente: [forum.mikrotik.com](https://forum.mikrotik.com/t/huawei-mobile-wifi-e5573-lte-modem/114088)
- Hilo de MikroTik sobre drivers RNDIS para módems 4G USB. — [forum.mikrotik.com: RNDIS driver for USB 4G Modems](https://forum.mikrotik.com/t/rndis-driver-for-usb-4g-modems/59816)
- Issue de OPNsense relacionado con módems. No lo revisé en detalle. — [github.com/opnsense/core/issues/1684](https://github.com/opnsense/core/issues/1684)

### Inferences
- En pfSense/OPNsense (FreeBSD), el soporte depende de que el E5576 se presente como CDC-ECM/NCM (drivers cdce/urndis). La necesidad de volver a ejecutar modeswitch lo hace poco robusto para instalaciones fijas.
- Una alternativa más fiable es conectar el E5576 por Wi-Fi, o poner una Pi u OpenWrt de puente que entregue Ethernet a la WAN del firewall.
- MikroTik es probablemente la opción más plug and play, por analogía con el E5573.

### Gaps
- No hay confirmación de la E5576 en pfSense, OPNsense ni MikroTik.
- No revisé el contenido del issue 1684 de OPNsense.
