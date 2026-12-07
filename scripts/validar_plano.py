#!/usr/bin/env python3
"""Valida um PLANO/ gerado pela skill orquestrador-sistemas-web.

Uso: python validar_plano.py <pasta PLANO> [--json]
Somente biblioteca padrão do Python 3.

Verifica: ownership.json válido; nenhuma sobreposição de globs entre
módulos nem com os compartilhados; branch/worktree/projeto Compose/portas
únicos; portas em 1024-65535 sem colisão; cada operationId e tabela em
exatamente um módulo (e cobertura do openapi.yaml, se existir); total de
prompts entre 3 e 8; cada prompt com as seções obrigatórias e o hash do
contrato correto; nenhum prompt de módulo autoriza editar compartilhado.

Códigos de saída: 0 ok · 2 estrutura/JSON · 3 ownership/sobreposição ·
4 unicidade/portas · 5 contrato (operationId/tabela) · 6 prompts.
Com várias falhas, sai o menor código entre elas.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

SECOES_COMUNS = ["Regras comuns", "Ciclo de engenharia", "Autoverificação",
                 "PROGRESSO", "Preflight", "Missão", "Ownership",
                 "Definição de pronto", "Regras de parada", "Relatório"]
SECOES_MODULO = ["Contrato aplicável", "Como validar", "Pedido de mudança",
                 "Retomada", "Segurança operacional", "não faça merge na main"]
SECOES_FINAL = ["Ordem de merge", "Protocolo de QA", "Veredito"]


def hash_contrato(plano: Path):
    contrato = plano / "contrato"
    if not contrato.is_dir():
        return None
    arquivos = sorted(
        (p for p in contrato.rglob("*") if p.is_file()),
        key=lambda p: p.relative_to(contrato).as_posix())
    if not arquivos:
        return None
    h = hashlib.sha256()
    for p in arquivos:
        h.update(p.relative_to(contrato).as_posix().encode("utf-8"))
        h.update(b"\0")
        h.update(p.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def segmentos(glob):
    return [s for s in glob.replace("\\", "/").strip("/").split("/") if s]


def globs_sobrepoem(a, b):
    """Sobreposição conservadora entre dois globs com * e **."""
    sa, sb = segmentos(a), segmentos(b)
    i = 0
    while i < len(sa) and i < len(sb):
        if sa[i] == "**" or sb[i] == "**":
            return True
        if sa[i] != sb[i] and "*" not in sa[i] and "*" not in sb[i]:
            return False
        i += 1
    # Um é prefixo do outro (ou iguais): sobrepõe se o resto é ** ou vazio,
    # ou se o mais curto termina em * (casa o restante).
    resto = (sa if len(sa) > len(sb) else sb)[i:]
    if not resto:
        return True
    curto = sa if len(sa) <= len(sb) else sb
    return resto[0] == "**" or (bool(curto) and "*" in curto[-1])


def validar(plano: Path):
    erros = []  # (codigo, mensagem)

    def erro(codigo, msg):
        erros.append((codigo, msg))

    arq_own = plano / "ownership.json"
    if not arq_own.is_file():
        return [(2, f"ownership.json não encontrado em {plano}")]
    try:
        own = json.loads(arq_own.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        return [(2, f"ownership.json inválido: {e}")]
    modulos = own.get("modulos")
    compartilhados = own.get("compartilhados", [])
    if not isinstance(modulos, list) or not modulos:
        return [(2, "ownership.json: 'modulos' deve ser lista não vazia")]
    if not isinstance(compartilhados, list):
        return [(2, "ownership.json: 'compartilhados' deve ser lista")]

    for m in modulos:
        for campo in ("nome", "branch", "worktree", "compose_project", "globs"):
            if not m.get(campo):
                erro(2, f"módulo {m.get('nome', '?')}: campo '{campo}' ausente/vazio")

    # Sobreposição de globs: módulo x módulo e módulo x compartilhados.
    for i, m in enumerate(modulos):
        for g in m.get("globs", []):
            for outro in modulos[i + 1:]:
                for g2 in outro.get("globs", []):
                    if globs_sobrepoem(g, g2):
                        erro(3, f"globs sobrepostos: {m['nome']} '{g}' x "
                                f"{outro['nome']} '{g2}'")
            for gc in compartilhados:
                if globs_sobrepoem(g, gc):
                    erro(3, f"glob do módulo {m['nome']} '{g}' sobrepõe "
                            f"compartilhado '{gc}'")

    # Unicidade e portas.
    for campo in ("nome", "branch", "worktree", "compose_project"):
        vistos = {}
        for m in modulos:
            v = m.get(campo)
            if v in vistos:
                erro(4, f"{campo} duplicado: '{v}' ({vistos[v]} e {m.get('nome')})")
            vistos[v] = m.get("nome")
    portas_vistas = {}
    for m in modulos:
        portas = list(m.get("portas", []))
        bloco = m.get("bloco_portas")
        if bloco:
            if (not isinstance(bloco, list) or len(bloco) != 2
                    or not all(isinstance(x, int) for x in bloco)
                    or bloco[0] > bloco[1]):
                erro(4, f"módulo {m.get('nome')}: bloco_portas inválido {bloco}")
            else:
                portas += list(range(bloco[0], bloco[1] + 1))
        if not portas:
            erro(4, f"módulo {m.get('nome')}: nenhuma porta declarada")
        for p in portas:
            if not isinstance(p, int) or not 1024 <= p <= 65535:
                erro(4, f"módulo {m.get('nome')}: porta fora de 1024-65535: {p}")
            elif p in portas_vistas:
                erro(4, f"porta {p} duplicada: {portas_vistas[p]} e {m.get('nome')}")
            else:
                portas_vistas[p] = m.get("nome")

    # operationIds e tabelas: exatamente um módulo.
    for campo in ("operationIds", "tabelas"):
        vistos = {}
        for m in modulos:
            for item in m.get(campo, []):
                if item in vistos:
                    erro(5, f"{campo[:-1]} '{item}' em dois módulos: "
                            f"{vistos[item]} e {m.get('nome')}")
                vistos[item] = m.get("nome")
    openapi = plano / "contrato" / "openapi.yaml"
    if openapi.is_file():
        ids_contrato = re.findall(r"operationId:\s*['\"]?([\w-]+)",
                                   openapi.read_text(encoding="utf-8", errors="replace"))
        atribuidos = [i for m in modulos for i in m.get("operationIds", [])]
        for oid in ids_contrato:
            if atribuidos.count(oid) != 1:
                erro(5, f"operationId '{oid}' do openapi.yaml atribuído a "
                        f"{atribuidos.count(oid)} módulo(s), esperado 1")
        for oid in atribuidos:
            if oid not in ids_contrato:
                erro(5, f"operationId '{oid}' atribuído mas ausente do openapi.yaml")

    # Hash do contrato.
    digest = hash_contrato(plano)
    arq_hash = plano / "CONTRATO.sha256"
    hash_declarado = None
    if digest is None:
        erro(6, "pasta contrato/ ausente ou vazia")
    elif not arq_hash.is_file():
        erro(6, "CONTRATO.sha256 ausente (rode gerar_hash_contrato.py)")
    else:
        hash_declarado = arq_hash.read_text(encoding="utf-8").strip().split()[0]
        if hash_declarado != digest:
            erro(6, f"hash divergente: CONTRATO.sha256={hash_declarado} "
                    f"recalculado={digest}")

    # Prompts.
    pasta_prompts = plano / "prompts"
    prompts = sorted(pasta_prompts.glob("*.md")) if pasta_prompts.is_dir() else []
    if not 3 <= len(prompts) <= 8:
        erro(6, f"total de prompts {len(prompts)} fora de 3-8")
    for p in prompts:
        texto = p.read_text(encoding="utf-8", errors="replace")
        nome = p.name.lower()
        secoes = list(SECOES_COMUNS)
        if "final" in nome or "integrador" in nome:
            secoes += SECOES_FINAL
        elif "fundacao" not in nome and "00" not in nome:
            secoes += SECOES_MODULO
            for linha in texto.splitlines():
                if re.search(r"(pode|autorizado|permitido).*(editar|alterar|criar)",
                             linha, re.IGNORECASE):
                    for gc in compartilhados:
                        base = gc.replace("/**", "").replace("/*", "")
                        if base and base in linha:
                            erro(6, f"{p.name}: autoriza editar compartilhado "
                                    f"'{gc}': {linha.strip()}")
        for secao in secoes:
            if secao.lower() not in texto.lower():
                erro(6, f"{p.name}: seção obrigatória ausente: '{secao}'")
        if hash_declarado and hash_declarado not in texto:
            erro(6, f"{p.name}: não contém o hash do contrato {hash_declarado}")
    return erros


def main(argv):
    args = [a for a in argv[1:] if a != "--json"]
    if len(args) != 1:
        print("uso: python validar_plano.py <pasta PLANO> [--json]", file=sys.stderr)
        return 2
    plano = Path(args[0])
    erros = validar(plano)
    if "--json" in argv:
        print(json.dumps({"ok": not erros,
                          "erros": [{"codigo": c, "mensagem": m} for c, m in erros]},
                         ensure_ascii=False, indent=2))
    elif erros:
        for codigo, msg in erros:
            print(f"ERRO[{codigo}] {msg}")
        print(f"REPROVADO: {len(erros)} erro(s)")
    else:
        print(f"OK: plano válido em {plano}")
    return min((c for c, _ in erros), default=0)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
