#!/usr/bin/env bash
# Al terminar la sesión: si hay trabajo que no llegó a main, Claude no puede cerrar.
# Regla de CLAUDE.md: "Lo que no está en main no existe".
entrada=$(cat)
# Si ya se le avisó una vez en este cierre, no insistir (evita un bucle).
echo "$entrada" | grep -q '"stop_hook_active": *true' && exit 0
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || exit 0
git fetch -q origin main 2>/dev/null || exit 0

motivo=""
if [ -n "$(git status --porcelain)" ]; then
  motivo="Hay cambios sin commitear."
fi
faltan=$(git rev-list --count origin/main..HEAD 2>/dev/null || echo 0)
if [ "$faltan" -gt 0 ]; then
  motivo="$motivo Hay $faltan commit(s) que main no tiene."
fi
[ -z "$motivo" ] && exit 0

printf '{"decision":"block","reason":"%s Seguí la sección Git de CLAUDE.md: llevalo a main (fast-forward, nunca --force) o decile a Pablo por qué no."}\n' "$motivo"
