#!/usr/bin/env python3
"""informe_personal.py — informe diario de la lista `personal`, sin modelo.

Lanzador de un trabajo programado: `hermes cron` exige que el script viva bajo
`$HERMES_HOME/scripts/`, así que acá queda el arranque aunque el proceso real
esté en otra parte —en este caso, el comando `informe` del skill
`nextcloud-tasks`, que rellena una plantilla con los campos de cada tarea.

Contrato (cron `no_agent`, el stdout se entrega tal cual):
  - hay algo que avisar → el informe en texto plano;
  - no hay nada nuevo    → stdout vacío, y entonces no se envía nada;
  - el skill no está     → stderr y exit 1, que el scheduler reporta como fallo.

La lista se configura en `~/.hermes/tareas/config.json` con
`{"tareas": {"informe_lista": "personal"}}`; sin esa clave se usa `personal`.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

TAREAS = Path(
    os.path.expanduser(
        "~/developers/ai/skills/productivity/nextcloud-tasks/scripts/tareas.py"
    )
)
CONFIG_VIVA = Path.home() / ".hermes" / "tareas" / "config.json"
CONFIG_DEL_SKILL = TAREAS.parent.parent / "config.json"


def lista_por_defecto() -> str:
    for ruta in (CONFIG_VIVA, CONFIG_DEL_SKILL):
        try:
            datos = json.loads(ruta.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        nombre = (datos.get("tareas") or {}).get("informe_lista")
        if nombre:
            return nombre
    return "personal"


def main() -> int:
    if not TAREAS.exists():
        print(f"informe: no encuentro {TAREAS}", file=sys.stderr)
        return 1
    proceso = subprocess.run(
        [sys.executable, str(TAREAS), "informe", "--lista", lista_por_defecto()],
        check=False,
        capture_output=True,
        text=True,
        timeout=300,
        env={**os.environ, "PYTHONPATH": str(TAREAS.parent)},
    )
    sys.stdout.write(proceso.stdout)
    if proceso.stderr:
        sys.stderr.write(proceso.stderr)
    return proceso.returncode


if __name__ == "__main__":
    sys.exit(main())
