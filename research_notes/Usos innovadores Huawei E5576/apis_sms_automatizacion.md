# APIs, librerías y proyectos de automatización/SMS para el Huawei E5576 (HiLink, 192.168.8.1)

Method note: GitHub metadata (stars, last push date) was collected on 2026-11-30 via GitHub repo search. "Last push" is the `pushed_at` field. GitHub issue search was unavailable from this session, so E5576-specific issue threads were not reviewed.

## 1. Which libraries expose the HiLink / LTE router API, and is the E5576 supported? Any E5576 quirks?

### Takeaway
The de facto standard is **Salamek/huawei-lte-api** (Python, about 544 stars, actively maintained, v3.0.0 released 2026-11-24). It lists **E5576-320** as tested. No library found lists **E5576-508** by name. Because HiLink firmware is unified across models, the -508 should behave the same as long as it runs HiLink (network mode) firmware. The main quirks are CSRF and session-token handling, login lockouts, and newer SCRAM (`password_type=4`) logins, which the library has supported since v3.0.0.

### Cited Findings
**Main libraries (all languages)**
- **Salamek/huawei-lte-api** (Python): about 544 stars, last push 2026-11-24, actively maintained. Its "Tested on" list includes **Huawei E5576-320**, E5573s-320, E5577Cs-321, E5180s-22, E5186s-22a and others. It requires "NETWork mode aka. HiLink" and "wont work with serial mode". Confirmed non-working devices: B2368-22 and B593s-22 — [README](https://github.com/Salamek/huawei-lte-api) · [PyPI](https://pypi.org/project/huawei-lte-api)
  - v3.0.0 (24 Nov 2026) adds two-step SCRAM login for routers reporting `password_type=4`, verifies the server signature, and falls back to legacy SHA-256 login. It also brings a breaking change in the DHCP settings API — [Releases](https://github.com/Salamek/huawei-lte-api/releases); release date from [PyPI JSON](https://pypi.org/pypi/huawei-lte-api/json)
  - v2.0.0 (Aug 2026) has breaking changes: `AuthorizedConnection` was removed (use `Connection`), `device.reboot()` was removed (use `device.set_control(ControlModeEnum.REBOOT)`), and `get_sms_list` now requires `SortTypeEnum`. It added CESU-8 support for emoji in SMS and six new endpoints. Many older tutorials and scripts therefore break on 2.x and later — [Releases](https://github.com/Salamek/huawei-lte-api/releases)
  - Requires Python >=3.9. Dependencies: requests, xmltodict, pycryptodomex — [PyPI JSON](https://pypi.org/pypi/huawei-lte-api/3.0.0/json)
  - It ships a USSD module with `ussd/status`, `ussd/get` and `ussd/send` endpoints — [Ussd.py](https://github.com/Salamek/huawei-lte-api/blob/master/huawei_lte_api/api/Ussd.py)
- **Salamek/huawei-lte-api-ts** (TypeScript/Node): about 58 stars, last push 2022-03-13, effectively stale. Published on npm as `huawei-lte-api` 0.1.1. Its README also mentions the E5576 — [GitHub](https://github.com/Salamek/huawei-lte-api-ts) · [npm](https://www.npmjs.com/package/huawei-lte-api)
- **icetee/huawei-lte-api-php** (PHP): about 14 stars, last push 2022-12-20. Port of Salamek; README mentions the E5576 — [GitHub](https://github.com/icetee/huawei-lte-api-php)
- **Narf-AI/huawei-lte-api** (Rust, API + CLI): about 4 stars, last push 2025-08-22 — [GitHub](https://github.com/Narf-AI/huawei-lte-api)
- **S1mpleTheBest/hilink** (Go, client + `hlcli` CLI): about 13 stars, last push 2020-03-29, abandoned. Supports USSD (`hlcli ussdcode`) — [GitHub](https://github.com/S1mpleTheBest/hilink)
- **pablo/huawei-modem-python-api-client** (`huaweisms`, Python): about 131 stars, last push 2022-10-29, semi-abandoned. Supports SMS, USSD (status/send/get), connected devices and reboot. The E5576 is not on its tested list — [GitHub](https://github.com/pablo/huawei-modem-python-api-client) · [PyPI](https://pypi.org/project/huawei-modem-api-client/1.1.4/)
- **ishan-marikar/dialog-router-api** (JS): about 70 stars, last push 2023-04-09. Built for Dialog (Sri Lanka) Huawei routers — [GitHub](https://github.com/ishan-marikar/dialog-router-api)
- **siphomateke/huawei-router-api** (JS): about 25 stars, last push 2022-04-08 — [GitHub](https://github.com/siphomateke/huawei-router-api)
- **pearlxcore/Huawei-Router-Tool** (C#, GUI): about 173 stars. The description says "Project is no longer maintained". Its wiki documents the HiLink API and notes that "HiLink software is unified", meaning modems and routers share the same WebUI files — [GitHub](https://github.com/pearlxcore/Huawei-Router-Tool) · [Wiki](https://github.com/pearlxcore/Huawei-Router-Tool/wiki)
- **trick77/huawei-hilink-status** (Python): about 49 stars, **archived**, last push 2017 — [GitHub](https://github.com/trick77/huawei-hilink-status)
- **pklaus/Huawei-Router_Python** (Python, E3372/E5332 XML API): about 11 stars, 2016, abandoned — [GitHub](https://github.com/pklaus/Huawei-Router_Python)
- Other npm packages: `huawei-hilink` 1.1.7 (vzakharchenko), `hilink-nodejs-sms` 2.0.3 (SMS sending only), `hilink-modem` 0.0.1 — [npm huawei-hilink](https://www.npmjs.org/package/huawei-hilink) · [npm hilink-nodejs-sms](https://www.npmjs.com/package/hilink-nodejs-sms) · [npm hilink-modem](https://www.npmjs.com/package/hilink-modem)
- API documentation: **weselow/E3372-HiLink-Api-Docs** (Russian, 2025-09-18) — [GitHub](https://github.com/weselow/E3372-HiLink-Api-Docs). A Bruno API collection is also available: **alrescha79-cmd/bruno-huawei-lte-api** (2026-08-26) — [GitHub](https://github.com/alrescha79-cmd/bruno-huawei-lte-api)

**E5576-specific projects (2024–2026)**
- **d-donne/mifi-control**: Expo + TypeScript mobile app that controls a Huawei Mobile WiFi, "tested on the E5576-320", through the local HiLink API at `http://192.168.8.1` with no backend. Its file `p-docs/auth.md` documents the auth quirks in detail (see below) — [README](https://github.com/d-donne/mifi-control) · [auth.md](https://github.com/d-donne/mifi-control/blob/HEAD/p-docs/auth.md)
- **vsaw/huawei-speed-tui** (TypeScript, terminal UI): live charts of download/upload speed, LTE and Wi-Fi signal, connected devices and ping, "built for the E5576-320". Last push 2026-10-04 — [GitHub](https://github.com/vsaw/huawei-speed-tui)
- **CypherRSA/huawei-e5576-auditor** (Python): endpoint auditor for the **E5576-856** and compatible Balong/HiLink devices. It handles `SesTokInfo`, session cookies and verification tokens. Last push 2026-10-12 — [GitHub](https://github.com/CypherRSA/huawei-e5576-auditor)
- **Home Assistant `huawei_lte`** (core integration, built on huawei-lte-api): sensors for signal, traffic, battery and SMS count; device tracker; SMS notify; switches for mobile data and guest Wi-Fi; buttons for reboot and clear traffic; preferred network mode select. It works on devices that the underlying library supports and does not list models. IoT class: Local Polling — [HA docs](https://www.home-assistant.io/integrations/huawei_lte)

**Auth and firmware quirks (E5576 and HiLink in general)**
- Session start: GET `/`, scrape `<meta name="csrf_token">`, and take the `SessionID` cookie. Each POST consumes a `__RequestVerificationToken`, and the pool refills from the `__RequestVerificationTokenone/two` response headers. A client that burns tokens on every GET causes "login storms" when polling — [mifi-control auth.md](https://github.com/d-donne/mifi-control/blob/HEAD/p-docs/auth.md)
- Login error codes: 108001/108002/108006 wrong credentials, **108007 too many attempts (lockout)**, 108003 already logged in, 115002 password change required. The `user/state-login` endpoint works without authentication and is a useful reachability probe — [mifi-control auth.md](https://github.com/d-donne/mifi-control/blob/HEAD/p-docs/auth.md)
- Calling `user/logout` matters. HA warns that an authenticated session from the integration can interfere with using the web UI in a browser at the same time, and the reverse — [HA docs](https://www.home-assistant.io/integrations/huawei_lte)
- Some E5576 units ship without HiLink mode (a serial/stick variant). A GL.iNet forum user found an E5576 that "does not work in HiLink mode" — [GL.iNet forum](https://forum.gl-inet.com/t/huawei-e5776-mifi-not-connected-properly/8902/6)
- Community reports on newer firmware: SMS functions "completely encrypted" on some newer models, and `hilink_login` removed on certain devices — [HA community, via search summary](https://community.home-assistant.io/t/use-huawei-lte-integration-to-send-sms-to-any-number/147709)

### Inferences
- For an E5576-508 in late 2026, the safest choice is huawei-lte-api ≥3.0. Its SCRAM support covers newer firmware that uses `password_type=4`, and the project is the most active.
- Ports to other languages (TS, PHP, Go) are frozen in 2020–2022. Expect them to fail on recent firmware if it uses SCRAM.
- The -508 suffix is a regional or operator variant. Shared HiLink firmware suggests the same API applies, but this has not been verified on real hardware.

### Gaps
- No public source found that confirms the **E5576-508** specifically (repo, issue or forum). Its typical firmware version and `password_type` remain unknown.
- Issues in the Salamek repo mentioning E5576 could not be reviewed (GitHub issue search was unavailable).

## 2. SMS gateway projects (Telegram, Email, Discord, Matrix, REST, MQTT, 2FA relays). Which work with the E5576?

### Takeaway
There are many forwarders, nearly all built on huawei-lte-api or direct HiLink HTTP calls. Only **yoratoni/huawei-router-sms-forwarding** explicitly lists E5576-320 compatibility, through huawei-lte-api. Most others were tested on E3372 sticks but use the same API, so they should work with the E5576 in HiLink mode. Gammu is not suitable for HiLink devices.

### Cited Findings
- **yoratoni/huawei-router-sms-forwarding** (Python CLI): about 21 stars, last push 2025-01-30. Forwards SMS to other numbers with whitelists and auto-replies triggered by text filters. Its README example auto-replies "NADALJUJ" to a Slovenian ISP to buy another 20 GB once the data cap hits. Built on huawei-lte-api; the compatibility list includes the E5576-320 — [GitHub](https://github.com/yoratoni/huawei-router-sms-forwarding)
- **chenwei791129/Huawei-LTE-Router-SMS-to-E-mail-Sender** (Python): SMS to email over Gmail SMTP. About 52 stars, last push 2026-10-26 — [GitHub](https://github.com/chenwei791129/Huawei-LTE-Router-SMS-to-E-mail-Sender)
- **evan-sm/hilink-sms-resender** (Go): forwards SMS to a private Telegram channel. About 5 stars, last push 2020-12-25, abandoned — [GitHub](https://github.com/evan-sm/hilink-sms-resender)
- **ngurah-bagus-trisna/huawei-lte-sms-to-telegram** (Python): read and send SMS from Telegram. 2025-07-19 — [GitHub](https://github.com/ngurah-bagus-trisna/huawei-lte-sms-to-telegram)
- **skogsmaskin/huawei-hilink-sms-gateway** (Python): REST API, receive via polling plus webhooks (Home Assistant etc.), **Prometheus Alertmanager → SMS** endpoint, and a `/metrics` endpoint. Tested on E3372-325. Last push 2026-01-04 — [GitHub](https://github.com/skogsmaskin/huawei-hilink-sms-gateway)
- **amirsepehrti/hilink-sms-gateway** (Python): web UI, REST API, send queue, **interactive USSD** with continue/end controls, multipart SMS reassembly, ntfy push, and Zabbix integration. Tested on E303 with firmware 22.318.27.00.00. Last push 2026-11-06 — [GitHub](https://github.com/amirsepehrti/hilink-sms-gateway)
- **patrickfav/hilink-sms-manager** (Go + Preact): self-hosted web inbox with Slack webhook. Last push 2026-11-21 — [GitHub](https://github.com/patrickfav/hilink-sms-manager)
- **flamebmf/hilink-sms-api** (Perl CGI): SMS gateway with dashboard and Zabbix webhook (E3372-325). 2026-06-18 — [GitHub](https://github.com/flamebmf/hilink-sms-api)
- **kingmacth/e5573s-hilink-sms** (Python + **ESP32**): CLI reader for E5573s-class MiFis, plus an ESP32 sketch (`esp32/e5573s_sms_forward.ino`) that polls for new SMS and forwards them without a PC. The E5573 is a sibling of the E5576. Last push 2026-11-02 — [GitHub](https://github.com/kingmacth/e5573s-hilink-sms)
- **mrg00l/Bash-toolbox-for-Huawei-LTE-API** (Bash): forwards SMS to Telegram, SMS, a **satellite messenger**, or syslog, and can be extended to Teams webhooks. About 6 stars, 2024-04-26 — [GitHub](https://github.com/mrg00l/Bash-toolbox-for-Huawei-LTE-API)
- **sleemburg/hlmon** (PHP): SMS repeater to SMS, email or Signal (and in principle MQTT). About 5 stars, last push 2023-04-13 — [GitHub](https://github.com/sleemburg/hlmon)
- **HariHend1973/E3372-bash** (about 20 stars, 2019) and **szewczyk-it/sms-sender** (2016): older Bash scripts — [E3372-bash](https://github.com/HariHend1973/E3372-bash) · [sms-sender](https://github.com/szewczyk-it/sms-sender)
- **rohan-molloy/sms-gateway**, with the write-up "building a SMS gateway from a Huawei USB modem" — [GitHub](https://www.github.com/rohan-molloy/sms-gateway)
- Node-RED: **@nickiv/node-red-huawei-sms** (0.1.2, 2025) has send, receive and generic API nodes with session handling, built for the E3372. **node-red-contrib-huawei-router** (2.0.2, 2023) covers status, reboot and data toggles — [flows.nodered.org](https://flows.nodered.org/node/@nickiv/node-red-huawei-sms) · [node-red-contrib-huawei-router](https://flows.nodered.org/node/node-red-contrib-huawei-router)
- Home Assistant: the `huawei_lte` integration only **sends** SMS (`notify.huawei_lte`). Receiving needs workarounds such as AppDaemon polling the inbox count every 3 minutes (reported on an E8372) — [HA forum: Read SMS from Huawei Router](https://community.home-assistant.io/t/read-sms-from-huawei-router/517094/3) · [HA docs](https://www.home-assistant.io/integrations/huawei_lte)
- MQTT: no maintained dedicated bridge was found. A community Python script publishes received SMS to an MQTT topic for Node-RED — [HA community howto](https://community.home-assistant.io/t/huawei-lte-notification-sms-howto/156048)
- **PlayFaster/ha-huawei-router-5g-monitor** (custom HA integration): signal stats, data usage, client tracking and **SMS management**. Lists E5573/E5577 MiFis in HiLink mode (not the E5576). Last push 2026-11-29 — [GitHub](https://github.com/PlayFaster/ha-huawei-router-5g-monitor)
- Gammu and the HA `sms` integration are for serial GSM modems. They "won't work" in HA OS/Container setups, and HiLink needs network mode instead — [HA sms integration](https://home-assistant.io/integrations/sms)

### Inferences
- The fastest route to an E5576 SMS→Telegram/Email relay is a small huawei-lte-api script (Python ≥3.9) or yoratoni's project. For a REST API with webhooks, skogsmaskin or amirsepehrti, since all of them use the same `sms/sms-list` and `sms/send-sms` endpoints.
- No forwarder was found specifically for Discord or Matrix. They are easy to add as webhook targets in gateways that already support webhooks or ntfy.

### Gaps
- No public test report was found for these gateways on an E5576 (other than yoratoni's list via Salamek).
- No dedicated, maintained HiLink↔MQTT bridge was found.

## 3. USSD, data-usage monitoring, auto-reboot, Prometheus/Grafana exporters, CLIs, dashboards

### Takeaway
USSD is exposed by the API (`ussd/send`, `ussd/get`, `ussd/status`) and wrapped by several libraries. Several Prometheus exporters exist (one actively maintained in 2026), plus Go/InfluxDB agents, CLIs and TUIs, some of them built for the E5576.

### Cited Findings
- USSD: huawei-lte-api has a `Ussd` class with `ussd/status`, `ussd/get` and `ussd/send` — [Ussd.py](https://github.com/Salamek/huawei-lte-api/blob/master/huawei_lte_api/api/Ussd.py). `huaweisms` supports ussd status/send/get — [pablo client](https://github.com/pablo/huawei-modem-python-api-client). `hlcli ussdcode` (Go) — [S1mpleTheBest/hilink](https://github.com/S1mpleTheBest/hilink). amirsepehrti's gateway adds interactive USSD menus — [GitHub](https://github.com/amirsepehrti/hilink-sms-gateway)
- Prometheus exporters: **rjlee/huawei_lte_exporter** (Python, about 12 stars, 2021, stale) — [GitHub](https://github.com/rjlee/huawei_lte_exporter). **imbo-fr/huawei-lte-exporter** (Python, last push 2026-11-28) — [GitHub](https://github.com/imbo-fr/huawei-lte-exporter). **herbetom/huawei-lte-exporter** (Python, 2026-10-26) — [GitHub](https://github.com/herbetom/huawei-lte-exporter). **eliecharra/hilink-exporter** (Go, 2020) — [GitHub](https://github.com/eliecharra/hilink-exporter). **azrod/huawei-lte-exporter** (Go, 2020) — [GitHub](https://github.com/azrod/huawei-lte-exporter)
- InfluxDB: **suhlig/agent-e5573** (Go) collects stats from the E5573 MiFi and publishes them to InfluxDB. About 5 stars, 2020 — [GitHub](https://github.com/suhlig/agent-e5573)
- CLIs: **maximilionus/hurocon** (Python CLI covering reboot, cellular info and SMS; last push 2022-07-22) — [GitHub](https://github.com/maximilionus/hurocon). **tombuildsstuff/huawei-e5573-mifi-cli** plus its Go SDK (2020) — [CLI](https://github.com/tombuildsstuff/huawei-e5573-mifi-cli) · [SDK](https://github.com/tombuildsstuff/huawei-e5573-mifi-sdk-go). **littlejo/huawei-lte-examples** (about 57 stars, 2025-03-06; traffic and signal monitoring examples) — [GitHub](https://github.com/littlejo/huawei-lte-examples). **justscribner/huawei-lte-api-scripts** (2020) — [GitHub](https://github.com/justscribner/huawei-lte-api-scripts)
- Dashboards and UIs: **vsaw/huawei-speed-tui** (E5576-320, terminal) — [GitHub](https://github.com/vsaw/huawei-speed-tui). **d-donne/mifi-control** (E5576-320, mobile app) — [GitHub](https://github.com/d-donne/mifi-control). **andreluis034/huawei-utility-page** (JS utility page, about 71 stars, 2021) — [GitHub](https://github.com/andreluis034/huawei-utility-page). **Sp0Xik/Hua4GMon** (Python, about 13 stars, last push 2026-11-30; LTE antenna aiming with real-time signal, cells and band lock, Windows .exe and Android) — [GitHub](https://github.com/Sp0Xik/Hua4GMon). **bencevans/huawei-mifi** (JS stats, 2020) — [GitHub](https://github.com/bencevans/huawei-mifi). **johanneswseitz/gnome-extension-huawei-status** (GNOME extension) — [GitHub](https://github.com/johanneswseitz/gnome-extension-huawei-status). **samdenty/huawei-mifi-indicator** — [GitHub](https://github.com/samdenty/huawei-mifi-indicator)
- Auto-reboot and watchdogs: **ferjflores/keep_connection** (Python; checks internet and restarts a Huawei MiFi E5836) — [GitHub](https://github.com/ferjflores/keep_connection). Home Assistant provides restart and clear-traffic buttons for automations — [HA docs](https://www.home-assistant.io/integrations/huawei_lte). In huawei-lte-api ≥2.0, reboot is `device.set_control(ControlModeEnum.REBOOT)` — [Releases](https://github.com/Salamek/huawei-lte-api/releases)

### Inferences
- A practical E5576 stack: imbo-fr/huawei-lte-exporter → Prometheus → Grafana (signal, traffic, battery), with Alertmanager → skogsmaskin's gateway to send alerts as SMS from the device itself.

### Gaps
- Not confirmed whether the 2026 exporters list the E5576 as tested (their READMEs do not mention it).

## 4. Novel and innovative uses

### Takeaway
The most creative projects use the router's SMS channel as an out-of-band control path. Examples: enabling mobile data and a reverse SSH tunnel on demand, auto-renewing data plans by SMS, relaying alerts as SMS, ESP32 forwarders without a PC, antenna aiming, and HA presence detection through the client list.

### Cited Findings
- **Out-of-band emergency access**: hlmon lets you send an SMS saying "connect" to switch on mobile data, change routes and start a program. The author uses it as an emergency reverse SSH path on a prepaid SIM, keeping data off until needed — [sleemburg/hlmon](https://github.com/sleemburg/hlmon)
- **Automatic plan renewal by SMS**: **e-onux/o2-on-demand-sms-sender** sends the free "WEITER" SMS to O2 (Germany) whenever the next 2 GB of high-speed data is due. It reboots the modem when speed drops and has a web panel and desktop app. Built on huawei-lte-api. Last push 2026-10-17 — [GitHub](https://github.com/e-onux/o2-on-demand-sms-sender). The same idea appears in yoratoni's auto-reply to a Slovenian ISP ("NADALJUJ") — [GitHub](https://github.com/yoratoni/huawei-router-sms-forwarding). **jtermors/huawei-sms** sends an SMS to renew service (2020) — [GitHub](https://github.com/jtermors/huawei-sms)
- **Monitoring alerts over SMS**: Prometheus Alertmanager → SMS — [skogsmaskin](https://github.com/skogsmaskin/huawei-hilink-sms-gateway). Zabbix → SMS, plus alerts when the internet is down and OTP reception — [amirsepehrti](https://github.com/amirsepehrti/hilink-sms-gateway) · [flamebmf](https://github.com/flamebmf/hilink-sms-api)
- **Satellite relay**: the Bash toolbox can forward SMS to a satellite messenger — [mrg00l](https://github.com/mrg00l/Bash-toolbox-for-Huawei-LTE-API)
- **PC-less forwarder on an ESP32** connected to the MiFi's Wi-Fi — [kingmacth/e5573s-hilink-sms](https://github.com/kingmacth/e5573s-hilink-sms)
- **Presence detection**: the HA integration's device_tracker uses the router's client list, so a phone joining the MiFi's Wi-Fi marks someone as home — [HA docs](https://www.home-assistant.io/integrations/huawei_lte)
- **Home alarms**: the HA thread "Send SMS with USB GSM modem when alarm triggered" collects many SMS-on-alarm setups. Several use HiLink, with reported problems receiving SMS via Gammu — [HA community](https://community.home-assistant.io/t/send-sms-with-usb-gsm-modem-when-alarm-triggered/28942/186)
- **SMS-controlled heating**: a Raspberry Pi with a UMTS stick, featured on Hackaday. Not HiLink-specific — [Hackaday tag umts](https://hackaday.com/tag/umts/)
- **Antenna aiming**: Hua4GMon shows real-time signal and cells with band lock — [Sp0Xik/Hua4GMon](https://github.com/Sp0Xik/Hua4GMon)
- **Native mobile app with no backend** for the E5576 — [d-donne/mifi-control](https://github.com/d-donne/mifi-control)
- **Security auditing** of E5576 endpoints (CSRF and session handling) — [CypherRSA/huawei-e5576-auditor](https://github.com/CypherRSA/huawei-e5576-auditor)

### Inferences
- Because the E5576 has a battery, it is especially suited to being a **portable, autonomous SMS gateway or alarm**: it keeps sending alerts during a power cut, and its battery level is exposed via the API/HA. This is an inference; no project was found that exploits this specifically.
- "Remote presence beacon" and "automated balance checks" can be built with existing pieces (USSD `ussd/send` plus periodic `ussd/get`, and the HA device_tracker). No dedicated public project for E5576 balance checks was found.

### Gaps
- No relevant Reddit or blog posts specific to the E5576 were found. Nothing on Hackaday covers the E5576 itself.
- No public project uses USSD for automatic balance top-up on the E5576. Only generic implementations exist.
