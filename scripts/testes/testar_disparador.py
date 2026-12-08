#!/usr/bin/env python3
"""Testes do disparador OpenBot com CLI falsa (sem OpenBot de verdade).

A CLI falsa é um script Python temporário que imita `list`, `agent
new-chat` e `run`, registrando cada chamada (com timestamp e stdin)
num arquivo JSONL apontado por FAKE_OPENBOT_LOG. Comportamento por
variáveis de ambiente: FAKE_OPENBOT_AGENTES (lista separada por
vírgula), FAKE_OPENBOT_EXIT3 (nome do prompt que retorna exit 3),
FAKE_OPENBOT_STATUS (concluido|andamento|nenhum) e
FAKE_OPENBOT_SLEEP (segundos por run).

Prova: dry-run não dispara; ordem de ondas 00 -> módulos paralelos ->
final; new-chat antes de cada run; exit 3 para e reporta sem disparar
o final; agentes insuficientes enfileira em lotes; gate de status sem
conclusão reprova e segura a onda seguinte.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DISPARADOR = RAIZ / "scripts" / "disparar_openbot.py"

CLI_FALSA = '''
import json, os, sys, time
from pathlib import Path
log = os.environ["FAKE_OPENBOT_LOG"]
def registrar(evento):
    evento["t"] = time.time()
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps(evento, ensure_ascii=False) + "\\n")
args = sys.argv[1:]
if args[:1] == ["list"]:
    registrar({"cmd": "list"})
    agentes = [a for a in os.environ.get(
        "FAKE_OPENBOT_AGENTES", "Skill-00,Skill-01").split(",") if a]
    print(json.dumps([{"name": a} for a in agentes]))
elif args[:2] == ["agent", "new-chat"]:
    registrar({"cmd": "new-chat", "agente": args[2]})
    print(json.dumps({"ok": True}))
elif args[:1] == ["run"]:
    agente = args[1]
    prompt = sys.stdin.read() if "-" in args else ""
    nome = ""
    for linha in prompt.splitlines():
        if linha.startswith("PROMPT:"):
            nome = linha.split(":", 1)[1].strip()
    registrar({"cmd": "run-inicio", "agente": agente, "prompt": nome,
               "id": args[args.index("--id") + 1] if "--id" in args else ""})
    time.sleep(float(os.environ.get("FAKE_OPENBOT_SLEEP", "0")))
    if nome and nome == os.environ.get("FAKE_OPENBOT_EXIT3", ""):
        registrar({"cmd": "run-fim", "agente": agente, "prompt": nome,
                   "exit": 3})
        print(json.dumps({"waiting": "Preciso de uma decisão humana."}))
        sys.exit(3)
    status = os.environ.get("FAKE_OPENBOT_STATUS", "concluido")
    plano = os.environ.get("FAKE_OPENBOT_PLANO", "")
    if plano and nome and status != "nenhum":
        base = nome[:-3] if nome.endswith(".md") else nome
        if base[:3].rstrip("-").isdigit() and not base.startswith("00-"):
            base = base.split("-", 1)[1]
        estado = "concluído" if status == "concluido" else "em andamento"
        destino = Path(plano) / "status" / (base + ".md")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(f"# Status\\n\\n- Estado: {estado}\\n",
                           encoding="utf-8")
    registrar({"cmd": "run-fim", "agente": agente, "prompt": nome,
               "exit": 0})
    print(json.dumps({"ok": True}))
else:
    print("comando desconhecido", file=sys.stderr)
    sys.exit(2)
'''


def montar_plano(pasta: Path, modulos=("01-modulo-a.md", "02-modulo-b.md")):
    prompts = pasta / "PLANO" / "prompts"
    prompts.mkdir(parents=True)
    (pasta / "PLANO" / "status").mkdir()
    for nome in ("00-fundacao.md",) + modulos + ("03-final-integrador.md",):
        (prompts / nome).write_text(
            f"PROMPT: {nome}\n\nConteúdo fictício de {nome}.\n",
            encoding="utf-8")
    return pasta


def rodar(tmp: Path, projeto: Path, extras=(), env_extra=None):
    cli_falsa = tmp / "openbot-cli-falsa.py"
    cli_falsa.write_text(CLI_FALSA, encoding="utf-8")
    log = tmp / f"chamadas-{projeto.name}.jsonl"
    env = dict(os.environ)
    env.update({"FAKE_OPENBOT_LOG": str(log),
                "FAKE_OPENBOT_PLANO": str(projeto / "PLANO")})
    env.update(env_extra or {})
    inicio = time.time()
    proc = subprocess.run(
        [sys.executable, str(DISPARADOR), str(projeto),
         "--node", sys.executable, "--cli", str(cli_falsa),
         "--timeout", "30s", *extras],
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    chamadas = []
    if log.is_file():
        chamadas = [json.loads(l) for l in
                    log.read_text(encoding="utf-8").splitlines() if l.strip()]
    return proc, chamadas, time.time() - inicio


def main():
    falhas = []

    def checar(nome, condicao, detalhe=""):
        print(f"[{'PASS' if condicao else 'FAIL'}] {nome}"
              + (f" — {detalhe}" if detalhe and not condicao else ""))
        if not condicao:
            falhas.append(nome)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # 1) Dry-run não dispara nada.
        projeto = montar_plano(tmp / "p1")
        proc, chamadas, _ = rodar(tmp, projeto, extras=["--dry-run"])
        checar("dry-run exit 0", proc.returncode == 0, proc.stdout + proc.stderr)
        checar("dry-run não dispara run/new-chat",
               not [c for c in chamadas if c["cmd"] in ("run-inicio",
                                                        "new-chat")],
               str(chamadas))
        checar("dry-run mostra as ondas",
               "onda 0" in proc.stdout and "onda 2" in proc.stdout)

        # 2) Ordem de ondas + paralelismo + new-chat antes de cada run.
        projeto = montar_plano(tmp / "p2")
        proc, chamadas, duracao = rodar(
            tmp, projeto, env_extra={"FAKE_OPENBOT_SLEEP": "0.4"})
        checar("fluxo completo exit 0", proc.returncode == 0,
               proc.stdout + proc.stderr)
        inicios = {c["prompt"]: c["t"] for c in chamadas
                   if c["cmd"] == "run-inicio"}
        fins = {c["prompt"]: c["t"] for c in chamadas
                if c["cmd"] == "run-fim"}
        checar("fundação termina antes dos módulos",
               fins["00-fundacao.md"] <= inicios["01-modulo-a.md"]
               and fins["00-fundacao.md"] <= inicios["02-modulo-b.md"])
        checar("módulos rodam em paralelo (sobreposição de tempo)",
               inicios["02-modulo-b.md"] < fins["01-modulo-a.md"]
               and inicios["01-modulo-a.md"] < fins["02-modulo-b.md"])
        checar("final só depois dos módulos",
               inicios["03-final-integrador.md"] >= fins["01-modulo-a.md"]
               and inicios["03-final-integrador.md"] >= fins["02-modulo-b.md"])
        sequencia = [(c["cmd"], c.get("agente")) for c in chamadas
                     if c["cmd"] in ("new-chat", "run-inicio")]
        # Em paralelo os registros intercalam; a garantia é por agente:
        # cada run-inicio é precedido de um new-chat do mesmo agente.
        pendentes, pares_ok = set(), True
        for cmd, agente in sequencia:
            if cmd == "new-chat":
                pendentes.add(agente)
            elif agente in pendentes:
                pendentes.discard(agente)
            else:
                pares_ok = False
        checar("new-chat antes de cada run, no mesmo agente",
               pares_ok and len(sequencia) == 8, str(sequencia))
        ids = [c["id"] for c in chamadas if c["cmd"] == "run-inicio"]
        checar("--id estável presente em todo run",
               len(ids) == 4 and all(i.startswith("skill-") for i in ids))

        # 3) Exit 3 (esperando pessoa) para e reporta; final não dispara.
        projeto = montar_plano(tmp / "p3")
        proc, chamadas, _ = rodar(
            tmp, projeto,
            env_extra={"FAKE_OPENBOT_EXIT3": "01-modulo-a.md"})
        checar("exit 3 propagado", proc.returncode == 3,
               f"exit={proc.returncode} {proc.stdout}")
        checar("exit 3 reporta agente esperando pessoa",
               "esperando uma pessoa" in proc.stdout)
        checar("exit 3 não dispara o final",
               not [c for c in chamadas
                    if c.get("prompt") == "03-final-integrador.md"])

        # 4) Agentes insuficientes: 1 agente, 2 módulos -> lotes.
        projeto = montar_plano(tmp / "p4")
        proc, chamadas, _ = rodar(
            tmp, projeto, extras=["--agentes", "Skill-00"])
        checar("pool de 1 agente completa tudo", proc.returncode == 0,
               proc.stdout + proc.stderr)
        inicios = {c["prompt"]: c["t"] for c in chamadas
                   if c["cmd"] == "run-inicio"}
        fins = {c["prompt"]: c["t"] for c in chamadas
                if c["cmd"] == "run-fim"}
        checar("módulos enfileirados sem sobreposição",
               inicios["02-modulo-b.md"] >= fins["01-modulo-a.md"]
               or inicios["01-modulo-a.md"] >= fins["02-modulo-b.md"])

        # 5) Gate de status: status sem conclusão segura a onda seguinte.
        projeto = montar_plano(tmp / "p5")
        proc, chamadas, _ = rodar(
            tmp, projeto, env_extra={"FAKE_OPENBOT_STATUS": "andamento"})
        checar("gate de status reprova (exit 6)", proc.returncode == 6,
               f"exit={proc.returncode} {proc.stdout}")
        checar("gate reprovado não dispara módulos nem final",
               not [c for c in chamadas if c.get("prompt") in
                    ("01-modulo-a.md", "03-final-integrador.md")])

    if falhas:
        print(f"FALHARAM: {falhas}")
        return 1
    print("TODOS OS TESTES DO DISPARADOR PASSARAM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
