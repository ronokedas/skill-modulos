#!/usr/bin/env python3
"""Disparador do modo automático OpenBot: executa um PLANO/ em ondas.

Uso:
  python disparar_openbot.py <pasta-do-projeto-ou-PLANO> [opções]
  python disparar_openbot.py C:\\Sistemas\\meu-sistema --dry-run
  python disparar_openbot.py C:\\Sistemas\\meu-sistema --agentes "Skill-00,Skill-01"

Somente biblioteca padrão do Python 3. Fala com o OpenBot SOMENTE pela
CLI oficial dele ("Local scripts"); nunca lê token nem arquivo interno
de automação diretamente.

O que faz, nesta ordem:
  onda 0: prompt 00-* (fundação), sozinho;
  onda 1: prompts de módulo, em paralelo (um agente por módulo; se
          houver menos agentes que módulos, enfileira em lotes);
  onda 2: prompt *-final* (integrador/QA), sozinho.

Antes de cada disparo roda `agent new-chat <agente>` (contexto limpo,
setup do agente fica). O disparo é `run <agente> - --wait --json
--timeout <cfg> --id <id-estável>` com o prompt inteiro via stdin. O
--id é hash do nome+conteúdo do prompt: rodar de novo com o mesmo
prompt é retry idempotente, não trabalho duplicado.

Gate entre ondas: além do exit 0 da CLI, se existir arquivo de status
do prompt em PLANO/status/ (ex.: 01-modulo-a.md -> status/modulo-a.md
ou status/01-modulo-a.md), ele precisa ter marca de conclusão
("Estado: concluído" ou equivalente). Status existente sem conclusão
= gate reprovado, onda seguinte NÃO dispara. Se não existir arquivo
de status, registra aviso e segue só pelo exit da CLI (documentado:
exit 0 prova que o turno terminou, não que o módulo se declarou
concluído — por isso o aviso fica no log e no resumo).

Exit 3 da CLI = agente esperando uma pessoa: a onda para, nenhum lote
nem onda seguinte dispara, e o relatório diz qual agente e o que a CLI
devolveu. O disparador nunca responde pelo usuário.

Pré-requisitos (setup único, ver references/12-modo-automatico-openbot.md):
pool de agentes trabalhadores já criado no OpenBot (a CLI não cria
agentes), cada um com "Local scripts" ligado manualmente em
Configurações do agente > Permissions. Limite da CLI: 30 mensagens/
hora por agente via scripts locais.

Códigos de saída deste script: 0 tudo concluído · 1 turno falhou/
recusado · 2 uso/estrutura do PLANO inválida · 3 agente esperando
pessoa · 4 timeout da espera (o trabalho pode continuar no OpenBot) ·
5 OpenBot inacessível ou agente não encontrado · 6 gate de status
reprovado.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

EXIT_OK, EXIT_FALHA, EXIT_USO = 0, 1, 2
EXIT_ESPERANDO, EXIT_TIMEOUT, EXIT_INACESSIVEL, EXIT_GATE = 3, 4, 5, 6
CLI_PADRAO = r"%LOCALAPPDATA%\Programs\OpenBot\resources\cli\openbot-cli.mjs"
MARCA_CONCLUSAO = re.compile(
    r"(estado\s*:\s*(conclu[ií]do|pronto|finalizado|done)"
    r"|\bconclu[ií]do\b|\bPRONTO\b)", re.IGNORECASE)
PRINT_LOCK = threading.Lock()


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"ERRO de uso: {message}", file=sys.stderr)
        raise SystemExit(EXIT_USO)


class Disparador:
    def __init__(self, args):
        self.args = args
        self.cli = args.cli or os.environ.get("OPENBOT_CLI") or \
            os.path.expandvars(CLI_PADRAO)
        self.node = args.node or os.environ.get("OPENBOT_NODE") or "node"
        self.resultados = []   # dicts por prompt, na ordem de conclusão
        self.avisos = []

    def log(self, msg):
        destino = sys.stderr if self.args.json else sys.stdout
        with PRINT_LOCK:
            print(msg, file=destino, flush=True)

    def aviso(self, msg):
        self.avisos.append(msg)
        self.log(f"AVISO: {msg}")

    # ---- CLI oficial do OpenBot -------------------------------------
    def chamar_cli(self, argumentos, stdin=None, timeout_s=None):
        cmd = [self.node, self.cli] + argumentos
        try:
            proc = subprocess.run(
                cmd, input=stdin, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=timeout_s)
            return proc.returncode, proc.stdout or "", proc.stderr or ""
        except FileNotFoundError:
            return EXIT_INACESSIVEL, "", (
                f"não achei '{self.node}' ou a CLI '{self.cli}'. "
                "Confira Node instalado e --cli/OPENBOT_CLI.")
        except subprocess.TimeoutExpired:
            return EXIT_TIMEOUT, "", "espera local estourou o timeout"

    def descobrir_agentes(self):
        codigo, saida, erro = self.chamar_cli(["list", "--json"],
                                              timeout_s=60)
        if codigo != 0:
            raise ErroDisparo(
                EXIT_INACESSIVEL,
                f"OpenBot inacessível via CLI (exit {codigo}): "
                f"{(erro or saida).strip()[:400]}")
        nomes = extrair_nomes(saida)
        if self.args.agentes:
            pedidos = [a.strip() for a in self.args.agentes.split(",")
                       if a.strip()]
            faltando = [a for a in pedidos if a not in nomes]
            if faltando:
                raise ErroDisparo(
                    EXIT_INACESSIVEL,
                    f"agente(s) não encontrado(s) no OpenBot: "
                    f"{', '.join(faltando)}. Disponíveis: "
                    f"{', '.join(nomes) or '(nenhum)'}")
            return pedidos
        if not nomes:
            raise ErroDisparo(
                EXIT_INACESSIVEL,
                "nenhum agente no OpenBot. Crie o pool uma única vez "
                "(references/12-modo-automatico-openbot.md) e ligue "
                "'Local scripts' em cada agente.")
        return nomes

    # ---- PLANO/ ------------------------------------------------------
    def carregar_ondas(self):
        plano = Path(self.args.plano)
        if (plano / "PLANO" / "prompts").is_dir():
            plano = plano / "PLANO"
        pasta_prompts = plano / "prompts"
        if not pasta_prompts.is_dir():
            raise ErroDisparo(
                EXIT_USO, f"não achei prompts em {pasta_prompts} "
                          "(passe a pasta do projeto ou a pasta PLANO/)")
        prompts = sorted(pasta_prompts.glob("*.md"))
        fundacao = [p for p in prompts if p.name.startswith("00-")]
        final = [p for p in prompts if "final" in p.stem.lower()]
        modulos = [p for p in prompts if p not in fundacao + final]
        if len(fundacao) != 1 or len(final) != 1 or not modulos:
            raise ErroDisparo(
                EXIT_USO,
                "PLANO/prompts precisa de exatamente um 00-*, pelo menos "
                f"um módulo e um *-final*; achei: "
                f"{[p.name for p in prompts]}")
        self.plano = plano
        return [("onda 0 · fundação", fundacao),
                ("onda 1 · módulos", modulos),
                ("onda 2 · final", final)]

    # ---- gate de status ----------------------------------------------
    def checar_status(self, prompt: Path):
        """Retorna (ok, detalhe). Sem arquivo de status: ok com aviso."""
        sem_prefixo = re.sub(r"^\d+-", "", prompt.stem)
        candidatos = [self.plano / "status" / f"{prompt.stem}.md",
                      self.plano / "status" / f"{sem_prefixo}.md"]
        for cand in candidatos:
            if cand.is_file():
                texto = cand.read_text(encoding="utf-8", errors="replace")
                if MARCA_CONCLUSAO.search(texto):
                    return True, f"status concluído em {cand.name}"
                return False, (f"{cand} existe mas não marca conclusão "
                               "(gate reprovado)")
        self.aviso(f"{prompt.name}: sem arquivo em PLANO/status/; "
                   "gate seguiu só pelo exit da CLI")
        return True, "sem arquivo de status (só exit da CLI)"

    # ---- disparo de um prompt ----------------------------------------
    def disparar(self, prompt: Path, agente: str):
        conteudo = prompt.read_text(encoding="utf-8", errors="replace")
        id_estavel = "skill-" + hashlib.sha256(
            (prompt.name + "\n" + conteudo).encode("utf-8")
        ).hexdigest()[:24]
        resultado = {"prompt": prompt.name, "agente": agente,
                     "id": id_estavel, "exit": None, "detalhe": ""}

        codigo, saida, erro = self.chamar_cli(
            ["agent", "new-chat", agente], timeout_s=120)
        if codigo != 0:
            resultado.update(
                exit=EXIT_INACESSIVEL if codigo == 5 else codigo,
                detalhe=f"new-chat falhou (exit {codigo}): "
                        f"{(erro or saida).strip()[:400]}")
            return resultado

        self.log(f"→ {prompt.name} → agente {agente} (disparando…)")
        codigo, saida, erro = self.chamar_cli(
            ["run", agente, "-", "--wait", "--timeout", self.args.timeout,
             "--id", id_estavel, "--json"],
            stdin=conteudo,
            timeout_s=timeout_para_segundos(self.args.timeout) + 120)
        resultado["exit"] = codigo
        detalhe = (saida or erro).strip()
        resultado["detalhe"] = detalhe[:1000]

        if codigo == 0:
            ok, gate = self.checar_status(prompt)
            resultado["gate_status"] = gate
            if not ok:
                resultado["exit"] = EXIT_GATE
                resultado["detalhe"] = gate
        self.log(f"{'✓' if resultado['exit'] == 0 else '✗'} "
                 f"{prompt.name} (agente {agente}) exit={resultado['exit']}"
                 + (f" — {resultado['detalhe'][:200]}"
                    if resultado["exit"] != 0 else ""))
        return resultado

    def rodar_onda(self, nome_onda, prompts, agentes):
        """Retorna exit da onda (0 se todos ok). Lotes se agentes < prompts."""
        self.log(f"\n== {nome_onda}: {[p.name for p in prompts]} ==")
        tamanho_lote = max(1, min(len(agentes), self.args.max_paralelo))
        for i in range(0, len(prompts), tamanho_lote):
            lote = prompts[i:i + tamanho_lote]
            if len(prompts) > tamanho_lote:
                self.log(f"-- lote {i // tamanho_lote + 1}: "
                         f"{[p.name for p in lote]}")
            with ThreadPoolExecutor(max_workers=len(lote)) as pool:
                futuros = [pool.submit(self.disparar, prompt,
                                       agentes[j % len(agentes)])
                           for j, prompt in enumerate(lote)]
                resultados = [f.result() for f in as_completed(futuros)]
            self.resultados.extend(
                sorted(resultados, key=lambda r: r["prompt"]))
            falhas = [r for r in resultados if r["exit"] != 0]
            if falhas:
                esperando = [r for r in falhas
                             if r["exit"] == EXIT_ESPERANDO]
                if esperando:
                    for r in esperando:
                        self.log(
                            f"PARADO: agente {r['agente']} ({r['prompt']}) "
                            "está esperando uma pessoa. O disparador não "
                            "responde por você — abra o OpenBot, responda "
                            f"lá e rode de novo (retry idempotente). "
                            f"Retorno da CLI: {r['detalhe'][:400]}")
                    return EXIT_ESPERANDO
                return falhas[0]["exit"]
        return EXIT_OK

    # ---- fluxo ---------------------------------------------------------
    def executar(self):
        ondas = self.carregar_ondas()
        if self.args.dry_run:
            try:
                agentes = self.descobrir_agentes()
            except ErroDisparo as e:
                agentes = []
                self.aviso(f"dry-run sem agentes confirmados: {e}")
            self.log("DRY-RUN — nada será enviado ao OpenBot.")
            self.log(f"PLANO: {self.plano}")
            self.log(f"Agentes: {agentes or '(não confirmados)'}")
            for nome_onda, prompts in ondas:
                for j, prompt in enumerate(prompts):
                    agente = agentes[j % len(agentes)] if agentes else "?"
                    self.log(f"  {nome_onda}: {prompt.name} → {agente} "
                             "(new-chat + run --wait)")
            return EXIT_OK

        agentes = self.descobrir_agentes()
        self.log(f"PLANO: {self.plano}")
        self.log(f"Agentes do pool: {', '.join(agentes)}")
        for nome_onda, prompts in ondas:
            codigo = self.rodar_onda(nome_onda, prompts, agentes)
            if codigo != EXIT_OK:
                self.log(f"\nInterrompido em {nome_onda} (exit {codigo}). "
                         "Ondas seguintes NÃO dispararam.")
                return codigo
        self.log("\nTodas as ondas concluídas.")
        return EXIT_OK

    def resumo(self, codigo):
        return {"exit": codigo, "plano": str(getattr(self, "plano", "")),
                "resultados": self.resultados, "avisos": self.avisos}


class ErroDisparo(Exception):
    def __init__(self, codigo, mensagem):
        super().__init__(mensagem)
        self.codigo = codigo


def extrair_nomes(saida_json: str):
    """Aceita os formatos plausíveis do `list --json` da CLI."""
    try:
        dados = json.loads(saida_json)
    except (ValueError, TypeError):
        return []
    if isinstance(dados, dict):
        for chave in ("agents", "agentes", "items", "results"):
            if isinstance(dados.get(chave), list):
                dados = dados[chave]
                break
        else:
            dados = [dados]
    nomes = []
    for item in dados if isinstance(dados, list) else []:
        if isinstance(item, str):
            nomes.append(item)
        elif isinstance(item, dict):
            for chave in ("name", "nome", "title", "id"):
                if item.get(chave):
                    nomes.append(str(item[chave]))
                    break
    return nomes


def timeout_para_segundos(texto: str) -> int:
    m = re.fullmatch(r"(\d+)\s*([smh])?", texto.strip().lower())
    if not m:
        return 7200
    valor = int(m.group(1))
    return valor * {"s": 1, "m": 60, "h": 3600}[m.group(2) or "s"]


def _utf8():
    for s in (sys.stdout, sys.stderr):
        try: s.reconfigure(encoding='utf-8', errors='replace')
        except Exception: pass


def main(argv=None):
    parser = Parser(description="Dispara um PLANO/ em ondas via OpenBot "
                                "(modo automático).")
    parser.add_argument("plano", help="pasta do projeto ou pasta PLANO/")
    parser.add_argument("--dry-run", action="store_true",
                        help="mostra o plano de disparo sem enviar nada")
    parser.add_argument("--agentes", default="",
                        help='limita o pool, ex.: "Skill-00,Skill-01"')
    parser.add_argument("--cli", default="",
                        help="caminho do openbot-cli.mjs "
                             "(ou env OPENBOT_CLI)")
    parser.add_argument("--node", default="",
                        help="executável do Node (ou env OPENBOT_NODE)")
    parser.add_argument("--timeout", default="2h",
                        help="timeout de espera por turno (ex.: 30m, 2h)")
    parser.add_argument("--max-paralelo", type=int, default=5,
                        help="máx. de módulos simultâneos (padrão 5)")
    parser.add_argument("--json", action="store_true",
                        help="resumo final em JSON no stdout "
                             "(log vai para stderr)")
    args = parser.parse_args(argv)
    if args.max_paralelo < 1:
        parser.error("--max-paralelo precisa ser >= 1")

    disparador = Disparador(args)
    try:
        codigo = disparador.executar()
    except ErroDisparo as e:
        disparador.log(f"ERRO: {e}")
        codigo = e.codigo
    if args.json:
        print(json.dumps(disparador.resumo(codigo),
                         ensure_ascii=False, indent=2))
    return codigo


if __name__ == "__main__":
    _utf8(); raise SystemExit(main())
