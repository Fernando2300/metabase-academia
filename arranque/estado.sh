#!/usr/bin/env bash
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"; T="$RAIZ/.metabase"
clear
echo "ACADEMIA CONECTA"
echo "A preparar o teu Metabase. A primeira vez demora alguns minutos."
echo "Não feches este separador."
for _ in $(seq 1 180); do
  if [ -f "$T/pronto" ]; then
    echo; echo "PRONTO. O Metabase abre num novo separador do navegador."
    echo "Se não abrir: separador PORTS (em baixo) > linha 3000 > ícone do globo."
    echo; echo "  E-mail:         aluno@example.com"; echo "  Palavra-passe:  Kamba-2026-dados"
    exit 0
  fi
  if [ -f "$T/erro" ]; then
    echo; echo "Algo falhou. Envia ao instrutor uma captura do texto abaixo:"; tail -n 15 "$T/configurar.log"; exit 1
  fi
  printf "."; sleep 5
done
echo; echo "Está a demorar demais. Avisa o instrutor."
