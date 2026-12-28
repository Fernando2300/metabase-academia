#!/usr/bin/env bash
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"; T="$RAIZ/.metabase"
falhou() {
  echo; echo; echo "Algo falhou. Copia o texto abaixo e envia-o ao instrutor:"
  echo "--- configurar"; tail -n 10 "$T/configurar.log" 2>/dev/null
  echo "--- metabase"; tail -n 15 "$T/metabase.log" 2>/dev/null | cut -c1-200
  exit 1
}
clear 2>/dev/null
echo "ACADEMIA CONECTA"
echo "A preparar o teu Metabase. A primeira vez demora alguns minutos."
echo "Não feches este separador."
bash "$RAIZ/arranque/iniciar.sh"
for _ in $(seq 1 150); do
  if [ -f "$T/pronto" ]; then
    echo; echo "PRONTO."
    if [ -n "${CODESPACE_NAME:-}" ]; then
      echo "Para abrir o Metabase, segura Ctrl (Cmd no Mac) e clica neste link:"
      echo; echo "  https://${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
    fi
    echo; echo "Os teus dados de acesso:"
    python3 -c 'import json,sys; a=json.load(open(sys.argv[1])); print("  E-mail:        ", a["email"]); print("  Palavra-passe: ", a["senha"])' "$T/acesso.json"
    echo "  (Se já mudaste a palavra-passe no Metabase, usa a tua.)"
    exit 0
  fi
  [ -f "$T/erro" ] && falhou
  pgrep -f /opt/metabase/metabase.jar >/dev/null || falhou
  printf "."; sleep 5
done
falhou
