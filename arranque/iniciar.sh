#!/usr/bin/env bash
# Arranca o Metabase na porta interna 3001 e só abre a 3000 quando está configurado.
set -u
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
TRAB="$RAIZ/.metabase"          # contas, perguntas e dashboards do aluno
mkdir -p "$TRAB/plugins"
if curl -fs http://localhost:3000/api/health >/dev/null 2>&1; then exit 0; fi
pkill -f "socat TCP-LISTEN:3000" 2>/dev/null
rm -f "$TRAB/pronto" "$TRAB/erro"
export MB_JETTY_HOST=127.0.0.1 MB_JETTY_PORT=3001
export MB_DB_FILE="$TRAB/metabase.db" MB_PLUGINS_DIR="$TRAB/plugins"
export MB_ANON_TRACKING_ENABLED=false MB_CHECK_FOR_UPDATES=false
if ! pgrep -f /opt/metabase/metabase.jar >/dev/null; then
  nohup setsid java -Xmx2g -jar /opt/metabase/metabase.jar >"$TRAB/metabase.log" 2>&1 </dev/null &
fi
nohup setsid bash -c "python3 '$RAIZ/arranque/configurar.py' '$RAIZ/dados/kamba.db' >'$TRAB/configurar.log' 2>&1 \
  && touch '$TRAB/pronto' && exec socat TCP-LISTEN:3000,fork,reuseaddr TCP:127.0.0.1:3001 \
  || touch '$TRAB/erro'" >/dev/null 2>&1 </dev/null &
exit 0
