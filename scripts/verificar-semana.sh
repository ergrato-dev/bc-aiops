#!/usr/bin/env bash
#
# Comprueba el proyecto de una semana.
#
#   ./scripts/verificar-semana.sh --doctor                    revisa tu equipo
#   ENTREGA=~/aiops-tu-dominio ./scripts/verificar-semana.sh 01
#
# No contiene lógica de ninguna semana: ejecuta las comprobaciones declaradas
# en bootcamp/week-NN-*/checks.json. Formato: docs/autograding.md.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

red()   { printf '\033[0;31m%s\033[0m\n' "$*"; }
green() { printf '\033[0;32m%s\033[0m\n' "$*"; }

doctor() {
  local failures=0 tool version memory
  for tool in git curl jq uv docker; do
    if version=$("$tool" --version 2>/dev/null | head -1); then
      green "OK     $version"
    else
      red "FALTA  $tool: consulta docs/setup-entorno.md"
      failures=$((failures + 1))
    fi
  done
  if docker info >/dev/null 2>&1; then
    green "OK     el motor de Docker responde"
    if version=$(docker compose version 2>/dev/null); then
      green "OK     $version"
    else
      red "FALTA  el plugin docker compose"
      failures=$((failures + 1))
    fi
    memory=$(($(docker info --format '{{.MemTotal}}') / 1024 / 1024 / 1024))
    if ((memory >= 11)); then
      green "OK     Docker dispone de $memory GB de RAM"
    else
      red "AVISO  Docker dispone de $memory GB de RAM; el bootcamp completo pide 12"
    fi
  else
    red "FALTA  el motor de Docker no responde: consulta docs/setup-entorno.md"
    failures=$((failures + 1))
  fi
  ((failures == 0)) || return 1
  green "Tu equipo está listo."
}

# Aserciones: exit0, exit!=0, stdout~REGEX y stdout!~REGEX.
assertion_holds() {
  local assertion="$1" code="$2" output="$3"
  case "$assertion" in
    exit0) ((code == 0)) ;;
    "exit!=0") ((code != 0)) ;;
    "stdout!~"*) ! grep -qE -- "${assertion#stdout!~}" <<<"$output" ;;
    stdout~*) grep -qE -- "${assertion#stdout~}" <<<"$output" ;;
    *) red "Aserción desconocida: $assertion"; exit 2 ;;
  esac
}

check_week() {
  local week="$1" dir file total=0 passed=0 description command assertion hint output code
  dir=$(find bootcamp -maxdepth 1 -type d -name "week-${week}-*" | head -1)
  file="$dir/checks.json"
  if [[ -z "$dir" || ! -f "$file" ]]; then
    red "La semana $week no existe o todavía no está publicada. Usa dos dígitos: 01, 02..."
    exit 2
  fi
  if [[ ! -d "${ENTREGA:-}" ]]; then
    red "Indica la carpeta de tu proyecto: ENTREGA=~/aiops-tu-dominio $0 $week"
    exit 2
  fi
  ENTREGA="$(cd "$ENTREGA" && pwd)"
  export ENTREGA ROOT
  export WEEK="$ROOT/$dir"

  printf 'Semana %s — %s\n\n' "$week" "$(jq -r .title "$file")"
  while IFS=$'\t' read -r description command assertion hint; do
    total=$((total + 1))
    # Cada comprobación corre dentro del proyecto. </dev/null evita que
    # consuma las comprobaciones que quedan por leer.
    if output=$(cd "$ENTREGA" && bash -o pipefail -c "$command" </dev/null 2>&1); then code=0; else code=$?; fi
    if assertion_holds "$assertion" "$code" "$output"; then
      green "  ✅ $description"
      passed=$((passed + 1))
    else
      red "  ❌ $description"
      printf '     pista: %s/%s\n' "$dir" "$hint"
    fi
  done < <(jq -r '.checks[] | [.description, .command, .assert, .hint] | join("\t")' "$file")

  printf '\n%s de %s comprobaciones superadas.\n' "$passed" "$total"
  ((passed == total))
}

case "${1:-}" in
  --doctor) doctor ;;
  [0-9][0-9]) check_week "$1" ;;
  *) sed -n '3,9p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
