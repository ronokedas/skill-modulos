# 03 — Plano mestre, contrato e ownership (Fase 3, Estado A)

## Conteúdo do plano mestre

Visão geral; arquitetura (diagrama Mermaid); modelo de dados; lista de
telas e fluxos; design brief (referência 08); ADRs (referência 02); matriz
de riscos; decomposição em módulos; ondas; estimativa de esforço por chat;
tabela de suposições da entrevista.

## Contrato congelado — `PLANO/contrato/` (somente leitura p/ módulos)

- `openapi.yaml` completo: cada operação com `operationId` único e
  **atribuída a exatamente um módulo**.
- Esquema do banco: tabelas, colunas, índices, constraints; **cada tabela
  atribuída a exatamente um módulo**.
- `design-tokens.json` (+ `DESIGN.md` na raiz do projeto como fonte única
  do design).
- Tabela de variáveis de ambiente (nome, obrigatória?, padrão, exemplo sem
  segredo real).
- **Tabela de portas e nomes**: por módulo — bloco de portas, nome do
  projeto Compose, branch, worktree.
- Convenções: erros, paginação, nomes, datas, i18n.
- Lista de **dependências aprovadas** de cada módulo (a fundação instala
  todas; módulo não instala nada).

`scripts/gerar_hash_contrato.py` calcula o hash dos arquivos do contrato e
grava em `PLANO/CONTRATO.sha256`. Todos os prompts carregam esse hash e o
conferem no preflight. Contrato mudou = hash muda = prompts velhos param.

## `PLANO/ownership.json` — formato

```json
{
  "projeto": "slug-do-projeto",
  "compartilhados": ["docker-compose.yml", "package.json", "src/app/**"],
  "modulos": [
    {
      "nome": "modulo-a",
      "branch": "modulo/modulo-a",
      "worktree": ".worktrees/modulo-a",
      "compose_project": "sistema-exemplo-modulo-a",
      "portas": [8111, 8112],
      "globs": ["backend/modules/modulo-a/**", "frontend/src/features/modulo-a/**"],
      "operationIds": ["listarRegistrosA"],
      "tabelas": ["modulo_a_registro_a"]
    }
  ]
}
```

Globs de módulos **não se sobrepõem** entre si nem com `compartilhados`.
`scripts/validar_plano.py` verifica isso objetivamente antes da entrega.

## Decomposição em módulos

- Total de prompts **3–8**: 1 fundação + 1–6 módulos + 1 final. Pequeno ou
  muito acoplado: diga que menos chats é melhor e use 3.
- **Fatias verticais** (banco + API + tela de um domínio), não horizontais
  (um chat só backend, outro só frontend): menos contratos cruzados e cada
  chat prova o resultado ponta a ponta.
- Componente de UI usado por **2+ módulos** → fundação; por 1 → esse módulo.
- Módulos dependem uns dos outros **só pelo contrato**, nunca por código.
  Precisa de dados de outro módulo? Usa o contrato dele com **mock gerado
  do OpenAPI**. Assim todos rodam em paralelo e existem só **3 ondas**:
  0 fundação, 1 módulos, 2 final. Não desacopla pelo contrato? **Funda**
  os dois módulos em um.
- Máximo recomendado: 4–5 chats simultâneos num PC comum (memória do
  Docker Desktop, portas). Informe o motivo no plano.

## Saída da fase

Plano mestre apresentado ao usuário e **parada** aguardando `aprovado`.
