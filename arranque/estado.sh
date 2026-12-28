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
    echo; echo "PRONTO. O Metabase abre num novo separador do navegador."
    if [ -n "${CODESPACE_NAME:-}" ]; then
      echo "Se não abrir, segura Ctrl (Cmd no Mac) e clica neste link:"
      echo; echo "  https://${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
    fi
    echo; echo "  E-mail:         aluno@example.com"; echo "  Palavra-passe:  Kamba-2026-dados"
    exit 0
  fi
  [ -f "$T/erro" ] && falhou
  pgrep -f /opt/metabase/metabase.jar >/dev/null || falhou
  printf "."; sleep 5
done
falhou
