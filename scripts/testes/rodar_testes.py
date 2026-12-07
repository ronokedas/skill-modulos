#!/usr/bin/env python3
"""Testes do validar_plano.py contra as fixtures desta pasta.

Uso: python rodar_testes.py   (de qualquer pasta)
Prova: plano válido passa (exit 0) e cada inválido reprova com o código
esperado. Sai 0 se tudo se comportar como esperado, 1 caso contrário.
"""
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
VALIDADOR = AQUI.parent / "validar_plano.py"
CASOS = [
    ("valido", 0),
    ("invalido-sobreposicao", 3),
    ("invalido-porta-duplicada", 4),
    ("invalido-hash-divergente", 6),
    ("invalido-secao-ausente", 6),
]


def main():
    falhas = 0
    for nome, esperado in CASOS:
        plano = AQUI / "fixtures" / nome / "PLANO"
        r = subprocess.run([sys.executable, str(VALIDADOR), str(plano)],
                           capture_output=True, text=True)
        ok = r.returncode == esperado
        falhas += 0 if ok else 1
        print(f"[{'PASS' if ok else 'FAIL'}] {nome}: exit={r.returncode} "
              f"(esperado {esperado})")
        for linha in (r.stdout + r.stderr).strip().splitlines():
            print(f"    {linha}")
    print("TODOS OS TESTES PASSARAM" if not falhas
          else f"{falhas} teste(s) falharam")
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
