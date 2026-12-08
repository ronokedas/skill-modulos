#!/usr/bin/env python3
"""Valida a própria skill orquestrador-sistemas-web (autoverificação).

Uso: python validar_skill.py [pasta da skill]   (padrão: pasta pai de scripts/)
Somente biblioteca padrão do Python 3. Saída 0 = ok; 1 = falhas listadas.

Verifica: frontmatter (name = orquestrador-sistemas-web, description
presente, <=1024 caracteres, com gatilho e gatilho negativo); SKILL.md
<=500 linhas; referências 00-12 + FONTES presentes e citadas no SKILL.md;
links/caminhos relativos citados nos .md da raiz e de references/ existem
(heurística: tokens `references/...`, `templates/...`, `scripts/...`,
`examples/...` entre crases); templates de prompt contêm ciclo de
engenharia, autoverificação, PROGRESSO, preflight e retomada (módulo);
trava anti-vestígio presente: scripts/preflight_destino.py e seu teste
existem e são citados no SKILL.md, no template da fundação, na
referência 04 e no COMO-USAR.md; modo automático OpenBot presente:
scripts/disparar_openbot.py, seu teste e a referência 12 existem e são
citados no SKILL.md, no PROMPT-ATIVACAO.txt e no COMO-USAR.md
(OpenBot/Codex são ferramentas genéricas permitidas); LICENSE e
.gitignore presentes (preparação para GitHub/backup);
trava anti-contaminação / padrão limpo: NENHUM arquivo da skill
(inclusive fixtures; única exceção é este próprio validador, que lista
os termos) pode conter nomes de sistemas, projetos, pessoas, pacotes ou
ferramentas específicas de usos anteriores, nem exemplos de nicho
específico. Termos proibidos (busca sem diferenciar maiúsculas):
Charral, painel-saude, ENGENHARIA-GPT, CasaPC, GPT-6, skill_pc_casa,
Profit, clinica-vet, clínica, clinica, veterinária, veterinaria,
Rosano, agenda, clientes. Exemplos e fixtures devem ser genéricos
(sistema-exemplo, modulo-a/modulo-b/...);
nenhuma versão fixa óbvia de tecnologia (heurística: nome conhecido +
número de versão maior, ex. "React 19", fora de fixtures; "Python 3" é
permitido por ser a linguagem dos scripts, sem minor fixado).
"""
import re
import sys
from pathlib import Path

REFS = [f"{i:02d}" for i in range(13)]  # 00..12
TEMPLATES_PROMPT = ["prompt-00-fundacao.md", "prompt-modulo.md",
                    "prompt-final-integrador.md"]
EXIGE_TEMPLATE = ["Ciclo de engenharia", "EXPLORE", "VERIFY", "REVIEW",
                  "Autoverificação", "PROGRESSO", "Preflight", "baseline",
                  "Padrão limpo"]
TECNOLOGIAS = ["React", "Vite", "Node", "Tailwind", "FastAPI", "PostgreSQL",
               "Next.js", "TypeScript", "Docker", "Playwright", "nginx",
               "Caddy", "Redis", "SQLite", "Vue", "Angular", "Django"]
# Trava anti-contaminação: ver docstring. Só este arquivo pode citar a lista.
TERMOS_PROIBIDOS = ["Charral", "painel-saude", "ENGENHARIA-GPT", "CasaPC",
                    "GPT-6", "skill_pc_casa", "Profit", "clinica-vet",
                    "clínica", "clinica", "veterinária", "veterinaria",
                    "Rosano", "agenda", "clientes"]


def validar(raiz: Path):
    erros = []

    def erro(msg):
        erros.append(msg)

    skill = raiz / "SKILL.md"
    if not skill.is_file():
        return ["SKILL.md não encontrado"]
    texto = skill.read_text(encoding="utf-8", errors="replace")
    linhas = texto.splitlines()
    if len(linhas) > 500:
        erro(f"SKILL.md com {len(linhas)} linhas (>500)")
    m = re.match(r"^---\n(.*?)\n---", texto, re.DOTALL)
    if not m:
        erro("SKILL.md sem frontmatter")
        fm = ""
    else:
        fm = m.group(1)
    if not re.search(r"^name:\s*orquestrador-sistemas-web\s*$", fm, re.M):
        erro("frontmatter: name != orquestrador-sistemas-web")
    md = re.search(r'^description:\s*"(.*)"\s*$', fm, re.M | re.DOTALL)
    if not md:
        erro("frontmatter: description ausente ou fora do formato esperado")
    else:
        desc = md.group(1)
        if len(desc) > 1024:
            erro(f"description com {len(desc)} caracteres (>1024)")
        if "Use quando" not in desc:
            erro("description sem gatilho ('Use quando ...')")
        if "Não use" not in desc:
            erro("description sem gatilho negativo ('Não use ...')")

    if "padrão limpo" not in texto.lower():
        erro("SKILL.md: falta a regra de padrão limpo/reutilizável")

    # Referências 00-12 + FONTES presentes e citadas.
    refs_dir = raiz / "references"
    for num in REFS:
        achados = list(refs_dir.glob(f"{num}-*.md")) if refs_dir.is_dir() else []
        if not achados:
            erro(f"references/{num}-*.md ausente")
        elif achados[0].name not in texto and f"`{num}`" not in texto \
                and f"{num}-" not in texto:
            erro(f"references/{achados[0].name} não citada no SKILL.md")
    if not (refs_dir / "FONTES.md").is_file():
        erro("references/FONTES.md ausente")

    # Templates de prompt com o núcleo embutido.
    for nome in TEMPLATES_PROMPT:
        arq = raiz / "templates" / nome
        if not arq.is_file():
            erro(f"templates/{nome} ausente")
            continue
        t = arq.read_text(encoding="utf-8", errors="replace")
        for termo in EXIGE_TEMPLATE:
            if termo.lower() not in t.lower():
                erro(f"templates/{nome}: falta '{termo}'")
    modulo = raiz / "templates" / "prompt-modulo.md"
    if modulo.is_file() and "retomada" not in modulo.read_text(
            encoding="utf-8", errors="replace").lower():
        erro("templates/prompt-modulo.md: falta 'Retomada'")

    # Trava anti-vestígio (preflight de destino/porta/nome) + GitHub.
    for rel in ("scripts/preflight_destino.py",
                "scripts/testes/testar_preflight.py",
                "LICENSE", ".gitignore"):
        if not (raiz / rel).is_file():
            erro(f"{rel} ausente")
    if "preflight_destino.py" not in texto:
        erro("SKILL.md: falta a trava anti-vestígio "
             "(scripts/preflight_destino.py)")
    for rel in ("templates/prompt-00-fundacao.md",
                "references/04-anti-conflito-multichat.md",
                "COMO-USAR.md"):
        arq = raiz / rel
        if arq.is_file():
            conteudo = arq.read_text(encoding="utf-8", errors="replace")
            if "preflight" not in conteudo.lower():
                erro(f"{rel}: falta a trava anti-vestígio (preflight)")

    # Modo automático OpenBot (disparo em ondas, referência 12).
    for rel in ("scripts/disparar_openbot.py",
                "scripts/testes/testar_disparador.py",
                "references/12-modo-automatico-openbot.md"):
        if not (raiz / rel).is_file():
            erro(f"{rel} ausente")
    if "disparar_openbot.py" not in texto:
        erro("SKILL.md: falta o modo automático "
             "(scripts/disparar_openbot.py)")
    if "12-modo-automatico-openbot" not in texto:
        erro("SKILL.md: falta citar references/12-modo-automatico-openbot.md")
    for rel in ("PROMPT-ATIVACAO.txt", "COMO-USAR.md"):
        arq = raiz / rel
        if arq.is_file():
            conteudo = arq.read_text(encoding="utf-8", errors="replace")
            if "openbot" not in conteudo.lower():
                erro(f"{rel}: falta o modo automático OpenBot")

    # Arquivos de texto da skill, INCLUSIVE fixtures (anti-contaminação
    # vale para tudo). Única exceção: este próprio validador.
    arquivos = [p for p in raiz.rglob("*")
                if p.is_file() and p.suffix in (".md", ".txt", ".py", ".tpl",
                                                ".json", ".yaml", ".yml",
                                                ".exemplo", ".sha256")
                and p.name != "validar_skill.py"]
    padrao_proibido = re.compile(
        "|".join(re.escape(x) for x in TERMOS_PROIBIDOS), re.IGNORECASE)
    padrao_caminho = re.compile(
        r"`((?:references|templates|scripts|examples)/[\w./*-]+)`")
    padrao_versao = re.compile(
        r"\b(" + "|".join(re.escape(t) for t in TECNOLOGIAS) +
        r")\s+v?\d+(?:\.\d+)?\b")
    for arq in arquivos:
        rel = arq.relative_to(raiz).as_posix()
        t = arq.read_text(encoding="utf-8", errors="replace")
        for num_linha, linha in enumerate(t.splitlines(), 1):
            baixa = linha.lower()
            mp = padrao_proibido.search(linha)
            if mp:
                erro(f"{rel}:{num_linha}: contaminação/padrão não limpo: "
                     f"termo proibido '{mp.group(0)}'")
            if "fixtures" in arq.parts:
                continue
            mv = padrao_versao.search(linha)
            if mv and "não" not in baixa and "exemplo" not in baixa:
                erro(f"{rel}:{num_linha}: versão fixa óbvia "
                     f"'{mv.group(0)}' (verifique no dia, não fixe)")
        # Caminhos citados: só raiz e references/ (templates citam
        # caminhos do projeto gerado, não desta skill).
        if arq.suffix == ".md" and arq.parent in (raiz, raiz / "references"):
            for caminho in padrao_caminho.findall(t):
                if "*" in caminho or "[" in caminho:
                    continue
                # Referências numeradas podem ser citadas só pelo prefixo.
                alvo = raiz / caminho.rstrip(".,;:")
                if not alvo.exists() and not list(
                        (raiz / Path(caminho).parent).glob(
                            Path(caminho).name + "*")) \
                        if (raiz / Path(caminho).parent).is_dir() else True:
                    erro(f"{rel}: caminho citado inexistente: {caminho}")
    return erros


def main(argv):
    raiz = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    erros = validar(raiz)
    if erros:
        for e in erros:
            print(f"ERRO: {e}")
        print(f"REPROVADO: {len(erros)} erro(s) em {raiz}")
        return 1
    print(f"OK: skill válida em {raiz}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
