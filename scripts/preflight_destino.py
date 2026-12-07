#!/usr/bin/env python3
"""Preflight anti-vestígio: destino, porta e nomes livres para sistema novo.

Uso:
  python preflight_destino.py --destino <pasta> --porta <n> [--nome <slug>]
                              [--json]

Somente biblioteca padrão do Python 3. Nunca cria, altera ou apaga nada:
é verificação somente leitura, para rodar ANTES de apresentar o plano e
de novo no Prompt 00 (fundação).

Verifica:
  1. Destino inexistente ou pasta vazia = ok. Destino sendo arquivo ou
     pasta com conteúdo = ERRO listando o que há (nunca sobrescrever
     sistema anterior nem dado do usuário).
  2. Porta livre em 127.0.0.1 = ok. Algo já escutando/vinculado nela =
     ERRO (provável sistema anterior ainda rodando ou outro serviço).
  3. Com --nome <slug> e Docker disponível: container ou volume com esse
     nome (ou começando por "<slug>-"/"<slug>_") já existente = ERRO.
     Docker ausente, parado ou sem resposta = aviso "não verificado",
     sem reprovar.

Códigos de saída: 0 ok · 2 destino ocupado · 3 porta ocupada ·
4 conflito de nome no Docker · 5 uso inválido. Com mais de um erro,
vale o primeiro nessa ordem (destino, porta, Docker); todos os erros
encontrados são listados mesmo assim.
"""
import argparse
import json
import shutil
import socket
import subprocess
import sys
from pathlib import Path

EXIT_OK, EXIT_DESTINO, EXIT_PORTA, EXIT_DOCKER, EXIT_USO = 0, 2, 3, 4, 5
MAX_LISTAR = 50


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"ERRO de uso: {message}", file=sys.stderr)
        raise SystemExit(EXIT_USO)


def checar_destino(destino: Path):
    """Retorna (ok, detalhe, conteudo)."""
    if not destino.exists():
        return True, "não existe (será criada)", []
    if not destino.is_dir():
        return False, "existe e não é pasta", []
    conteudo = sorted(p.name + ("/" if p.is_dir() else "")
                        for p in destino.iterdir())
    if conteudo:
        return False, f"pasta com {len(conteudo)} item(ns)", conteudo
    return True, "pasta vazia", []


def checar_porta(porta: int):
    """Retorna (ok, detalhe). Ocupada = conecta ou não consegue vincular."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        if s.connect_ex(("127.0.0.1", porta)) == 0:
            return False, "algo já escuta em 127.0.0.1 nesta porta"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", porta))
        except OSError as e:
            return False, f"não foi possível vincular em 127.0.0.1 ({e})"
    return True, "livre em 127.0.0.1"


def _docker_lista(args):
    """Lista nomes via Docker; None se Docker indisponível/sem resposta."""
    exe = shutil.which("docker")
    if not exe:
        return None
    try:
        r = subprocess.run([exe] + args, capture_output=True, text=True,
                           timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    return [linha.strip() for linha in r.stdout.splitlines() if linha.strip()]


def checar_docker(slug: str):
    """Retorna (estado, conflitos): estado ok|conflito|nao_verificado."""
    containers = _docker_lista(["ps", "-a", "--format", "{{.Names}}"])
    volumes = _docker_lista(["volume", "ls", "--format", "{{.Name}}"])
    if containers is None or volumes is None:
        return "nao_verificado", []
    conflitos = []
    for tipo, nomes in (("container", containers), ("volume", volumes)):
        for nome in nomes:
            if nome == slug or nome.startswith(slug + "-") \
                    or nome.startswith(slug + "_"):
                conflitos.append(f"{tipo} '{nome}'")
    return ("conflito" if conflitos else "ok"), conflitos


def main(argv=None):
    p = Parser(description="Preflight anti-vestígio de destino/porta/nome.")
    p.add_argument("--destino", required=True, help="pasta do sistema novo")
    p.add_argument("--porta", required=True, type=int,
                   help="porta principal planejada (1024-65535)")
    p.add_argument("--nome", default=None,
                   help="slug do projeto (confere container/volume)")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    args = p.parse_args(argv)

    if not 1024 <= args.porta <= 65535:
        print(f"ERRO de uso: porta {args.porta} fora de 1024-65535",
              file=sys.stderr)
        return EXIT_USO
    if args.nome is not None and not all(
            c.islower() or c.isdigit() or c == "-" for c in args.nome):
        print("ERRO de uso: --nome deve ser slug (minúsculas, dígitos, '-')",
              file=sys.stderr)
        return EXIT_USO

    destino = Path(args.destino)
    erros, avisos = [], []
    verificacoes = {}

    ok, detalhe, conteudo = checar_destino(destino)
    verificacoes["destino"] = {"ok": ok, "detalhe": detalhe,
                               "conteudo": conteudo[:MAX_LISTAR]}
    if not ok:
        erros.append((EXIT_DESTINO,
                      f"destino ocupado: {destino} ({detalhe})"
                      + (f": {', '.join(conteudo[:MAX_LISTAR])}"
                         + (" ..." if len(conteudo) > MAX_LISTAR else "")
                         if conteudo else "")
                      + " — nunca sobrescrever; escolha outra pasta ou "
                        "peça ao usuário para decidir o destino do que há"))

    ok, detalhe = checar_porta(args.porta)
    verificacoes["porta"] = {"ok": ok, "porta": args.porta,
                             "detalhe": detalhe}
    if not ok:
        erros.append((EXIT_PORTA,
                      f"porta {args.porta} ocupada ({detalhe}) — provável "
                      "sistema anterior rodando ou outro serviço; escolha "
                      "outra porta no plano"))

    if args.nome:
        estado, conflitos = checar_docker(args.nome)
        verificacoes["docker"] = {"estado": estado, "nome": args.nome,
                                  "conflitos": conflitos}
        if estado == "conflito":
            erros.append((EXIT_DOCKER,
                          "nome já usado no Docker: "
                          + ", ".join(conflitos)
                          + " — provável vestígio de sistema anterior; "
                            "escolha outro slug ou peça ao usuário para "
                            "decidir a remoção"))
        elif estado == "nao_verificado":
            avisos.append("Docker não verificado (ausente, parado ou sem "
                          "resposta): container/volume com o nome "
                          f"'{args.nome}' não puderam ser conferidos")
    else:
        verificacoes["docker"] = {"estado": "nao_verificado",
                                  "detalhe": "--nome não informado"}

    resultado = {
        "ok": not erros,
        "destino": str(destino),
        "porta": args.porta,
        "nome": args.nome,
        "verificacoes": verificacoes,
        "erros": [msg for _, msg in erros],
        "avisos": avisos,
    }
    if args.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    else:
        d = verificacoes["destino"]
        print(f"{'OK  ' if d['ok'] else 'ERRO'} destino {destino}: "
              f"{d['detalhe']}")
        pt = verificacoes["porta"]
        print(f"{'OK  ' if pt['ok'] else 'ERRO'} porta {args.porta}: "
              f"{pt['detalhe']}")
        dk = verificacoes["docker"]
        if dk["estado"] == "ok":
            print(f"OK   docker: nenhum container/volume '{args.nome}*'")
        elif dk["estado"] == "conflito":
            print(f"ERRO docker: {', '.join(dk['conflitos'])}")
        for msg in resultado["erros"]:
            print(f"ERRO: {msg}")
        for msg in avisos:
            print(f"AVISO: {msg}")
        print("PREFLIGHT OK: destino, porta e nomes livres"
              if not erros else
              "PREFLIGHT REPROVADO: pare e avise o usuário; "
              "sugira alternativa, nunca sobrescreva")
    return erros[0][0] if erros else EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
