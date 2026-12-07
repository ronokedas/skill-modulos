#!/usr/bin/env python3
"""Gera PLANO/CONTRATO.sha256: hash determinístico de PLANO/contrato/.

Uso: python gerar_hash_contrato.py <pasta PLANO>
Somente biblioteca padrão. Algoritmo: para cada arquivo sob contrato/
(ordenado pelo caminho relativo POSIX), alimenta o SHA-256 com
caminho + NUL + bytes do arquivo + NUL.
"""
import hashlib
import sys
from pathlib import Path


def hash_contrato(plano: Path) -> str:
    contrato = plano / "contrato"
    if not contrato.is_dir():
        raise FileNotFoundError(f"pasta do contrato não encontrada: {contrato}")
    arquivos = sorted(
        (p for p in contrato.rglob("*") if p.is_file()),
        key=lambda p: p.relative_to(contrato).as_posix(),
    )
    if not arquivos:
        raise ValueError(f"nenhum arquivo em {contrato}")
    h = hashlib.sha256()
    for p in arquivos:
        h.update(p.relative_to(contrato).as_posix().encode("utf-8"))
        h.update(b"\0")
        h.update(p.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def main(argv):
    if len(argv) != 2:
        print("uso: python gerar_hash_contrato.py <pasta PLANO>", file=sys.stderr)
        return 2
    plano = Path(argv[1])
    try:
        digest = hash_contrato(plano)
    except (FileNotFoundError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 2
    destino = plano / "CONTRATO.sha256"
    destino.write_text(digest + "\n", encoding="utf-8")
    print(digest)
    print(f"gravado em {destino}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
