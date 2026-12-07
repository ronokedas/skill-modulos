#!/usr/bin/env python3
"""Testes do preflight_destino.py (destino, porta, saída JSON).

Uso: python testar_preflight.py   (de qualquer pasta)
Cobre: destino inexistente ok, destino vazio ok, destino com arquivo
reprova (exit 2), destino sendo arquivo reprova (exit 2), porta livre
ok, porta ocupada reprova (exit 3, socket temporário escutando),
--json válido e uso inválido (exit 5). Sai 0 se tudo passar.
"""
import json
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SCRIPT = AQUI.parent / "preflight_destino.py"


def rodar(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args],
                          capture_output=True, text=True)


def porta_livre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    falhas = []

    def caso(nome, condicao, detalhe=""):
        print(f"[{'PASS' if condicao else 'FAIL'}] {nome} {detalhe}")
        if not condicao:
            falhas.append(nome)

    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        livre = str(porta_livre())

        r = rodar("--destino", str(base / "novo"), "--porta", livre)
        caso("destino inexistente ok", r.returncode == 0,
             f"exit={r.returncode}")

        vazio = base / "vazio"
        vazio.mkdir()
        r = rodar("--destino", str(vazio), "--porta", livre)
        caso("destino vazio ok", r.returncode == 0, f"exit={r.returncode}")

        ocupado = base / "ocupado"
        ocupado.mkdir()
        (ocupado / "sistema-anterior.txt").write_text("vestígio",
                                                      encoding="utf-8")
        r = rodar("--destino", str(ocupado), "--porta", livre)
        caso("destino com arquivo reprova", r.returncode == 2
             and "sistema-anterior.txt" in r.stdout,
             f"exit={r.returncode}")

        arquivo = base / "arquivo"
        arquivo.write_text("x", encoding="utf-8")
        r = rodar("--destino", str(arquivo), "--porta", livre)
        caso("destino sendo arquivo reprova", r.returncode == 2,
             f"exit={r.returncode}")

        with socket.socket() as escuta:
            escuta.bind(("127.0.0.1", 0))
            escuta.listen(1)
            porta_ocupada = str(escuta.getsockname()[1])
            r = rodar("--destino", str(base / "novo2"),
                      "--porta", porta_ocupada)
            caso("porta ocupada reprova", r.returncode == 3,
                 f"exit={r.returncode}")

        r = rodar("--destino", str(base / "novo3"), "--porta", livre,
                  "--nome", "sistema-exemplo", "--json")
        try:
            dados = json.loads(r.stdout)
            json_ok = dados["ok"] is True and dados["erros"] == []
        except (ValueError, KeyError):
            json_ok = False
        caso("--json válido e ok", r.returncode == 0 and json_ok,
             f"exit={r.returncode}")

        r = rodar("--destino", str(base / "novo4"), "--porta", "80")
        caso("porta fora da faixa é uso inválido", r.returncode == 5,
             f"exit={r.returncode}")

    print("TODOS OS TESTES DE PREFLIGHT PASSARAM" if not falhas
          else f"{len(falhas)} teste(s) de preflight falharam")
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
