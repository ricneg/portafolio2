#!/bin/bash
# Instala el centro E5576 en macOS.
#   ./instalar_mac.sh            -> crea el entorno e instala dependencias
#   ./instalar_mac.sh --siempre  -> además lo deja corriendo en segundo plano
#                                   y arrancando solo al iniciar sesión
#   ./instalar_mac.sh --quitar   -> quita el arranque automático
set -euo pipefail
cd "$(dirname "$0")"
DIR="$(pwd)"
ETIQUETA="com.usuario.e5576hub"
PLIST="$HOME/Library/LaunchAgents/$ETIQUETA.plist"

if [[ "${1:-}" == "--quitar" ]]; then
  launchctl bootout "gui/$(id -u)" "$PLIST" 2>/dev/null || true
  rm -f "$PLIST"
  echo "Arranque automático quitado."
  exit 0
fi

if ! command -v python3 >/dev/null; then
  echo "Falta Python 3. Instálalo con:  xcode-select --install   (o desde python.org)"
  exit 1
fi

echo "→ Creando entorno de Python en $DIR/venv"
python3 -m venv venv
./venv/bin/pip install --quiet --upgrade pip
./venv/bin/pip install --quiet -r requirements.txt
mkdir -p datos

if [[ ! -f config.toml ]]; then
  cp config.ejemplo.toml config.toml
  chmod 600 config.toml
  echo "→ Creé config.toml. Ábrelo y pon tu contraseña del router y tu bot de Telegram:"
  echo "     open -e \"$DIR/config.toml\""
fi

if [[ "${1:-}" == "--siempre" ]]; then
  mkdir -p "$HOME/Library/LaunchAgents"
  cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$ETIQUETA</string>
  <key>ProgramArguments</key>
  <array>
    <string>$DIR/venv/bin/python</string>
    <string>$DIR/hub.py</string>
  </array>
  <key>WorkingDirectory</key><string>$DIR</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$DIR/datos/hub.log</string>
  <key>StandardErrorPath</key><string>$DIR/datos/hub.log</string>
</dict>
</plist>
EOF
  launchctl bootout "gui/$(id -u)" "$PLIST" 2>/dev/null || true
  launchctl bootstrap "gui/$(id -u)" "$PLIST"
  echo "→ Listo: corre en segundo plano y arranca solo al iniciar sesión."
  echo "   Ver registro:  tail -f \"$DIR/datos/hub.log\""
fi

echo "Para probar la conexión:  ./venv/bin/python hub.py --probar"
