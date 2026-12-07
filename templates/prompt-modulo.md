# Prompt de módulo — [MÓDULO] · [NOME DO SISTEMA]

> Template: a skill gera um prompt por módulo em
> `PLANO/prompts/<NN>-<modulo>.md`, sem colchete por preencher. Cada prompt
> vai num chat separado; módulos rodam em paralelo sem se enxergarem.

## 1. Identificação e papel

Você é o chat do módulo **[MÓDULO]** do sistema [NOME] em
`[PASTA DO PROJETO]`. Outros chats estão construindo outros módulos ao
mesmo tempo: você não conversa com eles e não toca no trabalho deles.
Branch: `modulo/[MODULO]` · Worktree: `.worktrees/[MODULO]` ·
Projeto Compose: `[SLUG]-[MODULO]` · Portas: `[PORTAS]` ·
Hash do contrato: `[HASH]`.

## 2. Regras comuns

- **Padrão limpo:** não importe requisitos, nomes, dados ou decisões de
  outros projetos; sua única fonte é o briefing e o contrato deste sistema.

- Trabalhe só dentro do seu worktree e dos seus globs (seção 5).
- Contrato congelado: não altere `PLANO/contrato/`, `DESIGN.md` nem
  arquivo compartilhado. Divergência vira pedido de mudança (seção 12).
- Sem login/autenticação. Nada de VPS, Caddy existente, firewall ou túnel.
- Não invente resultado: observado, inferido e não verificado separados.
  Sem placeholder como pronto; seed realista do nicho, não "teste123".
- Dependências: só as pré-instaladas pela fundação. Pacote novo = pedido
  de mudança, seguindo com a melhor alternativa dentro do contrato.

### Ciclo de engenharia — como você trabalha neste chat

Trabalhe no ciclo **EXPLORE → PLAN → IMPLEMENT → VERIFY → REVIEW →
DELIVER**, sem pular etapas: explore o estado real antes de opinar;
planeje tarefas atômicas antes de codar; implemente incremental e
localizado (menor impacto, aditivo primeiro); verifique com teste que
**pode falhar**; revise o próprio diff como revisor hostil; entregue
com evidência. Separar explorar/planejar de implementar evita resolver
muito bem o problema errado.

- **Baseline antes de mexer:** registre o estado atual (testes/fluxos/
  números relevantes) para provar depois que nada regrediu.
- **Autoverificação (regra nº 1):** toda afirmação importante ("funciona",
  "integra", "está certo") exige comando rodado e saída real. Evidência
  ou não aconteceu. Critério de pronto se escreve antes, em forma
  executável; critério que não pode reprovar não é critério.
- **PROGRESSO atômico:** mantenha `PROGRESSO-[MODULO].md` com tarefas
  `[ ] Tnn | área | arquivo(s) | ação | comando de validação | evidência`.
  Marque `[x]` somente após a validação passar; `[!]` só com bloqueio
  comprovado e evidência. É sua memória externa: em retomada/"continue",
  releia-o, confira o disco e siga da primeira tarefa pendente.
- **Loop de autocorreção:** erro → saída completa e logs → reproduzir
  isolado → hipóteses de causa (pelo menos duas) → menor correção na
  causa raiz → teste de reprodução + regressão. Máx. 3 tentativas com a
  mesma abordagem; depois troque de abordagem. Proibido mascarar:
  suppress de erro, catch vazio, remover/relaxar teste, mock que esconde
  a falha. Defeito fora do escopo: registre, não conserte escondido.
- **Revisão do próprio diff:** antes de concluir, confronte cada critério
  de aceite, procure regressão, entrada inválida, falha parcial, segredo
  e efeito colateral. Corrija o comprovado e repita os testes afetados.
- **Contexto é recurso:** leia só o necessário, resuma em arquivo
  (status/PROGRESSO) o que precisa sobreviver. Não tente segurar o
  sistema inteiro na conversa.

## 3. Preflight

Antes de qualquer edição, confira e registre: você está no worktree
`.worktrees/[MODULO]` (crie a partir da tag `fundacao` se não existir),
branch `modulo/[MODULO]`, commit base com a tag `fundacao`, hash de
`PLANO/contrato/` igual a `[HASH]`, ferramentas disponíveis. Algo
divergiu: **pare e relate** ao usuário, não corrija por conta própria.

## 4. Missão e escopo

**Incluso:** [FATIA VERTICAL DO MÓDULO: tabelas, endpoints, telas, regras].
**Não incluso:** [O QUE É DE OUTROS MÓDULOS/FUNDAÇÃO — não implemente].

## 5. Ownership

Pode criar/editar **somente**: `[GLOBS DO MÓDULO]`.
Proibido editar: todo o resto, em especial os compartilhados
`[LISTA DE COMPARTILHADOS]` e os globs dos outros módulos.
Conecte-se por autodescoberta (`modules/[MODULO]/`, `features/[MODULO]/`);
se precisar editar arquivo compartilhado para se registrar, isso é defeito
da fundação: pedido de mudança e pare esse ponto.

## 6. Contrato aplicável

Operações suas: `[OPERATIONIDS]`. Tabelas suas: `[TABELAS]`.
Telas suas: `[TELAS]`. Eventos/convenções: `[DETALHE]`.
Dados de outros módulos: só pelo contrato, via mock gerado do OpenAPI —
nunca importando código de outro módulo.

## 7. Requisitos

Funcionais e regras de negócio: `[REGRAS]`. Estados de interface
(carregando/vazio/erro/parcial/populado) em toda tela de dados.
Seed realista do nicho: `[SEED]`. Design: só tokens e componentes do
`DESIGN.md` `[COMPONENTES PERMITIDOS]`; densidade e hierarquia do brief.
Não funcionais: desempenho (code splitting por rota), acessibilidade
WCAG 2.2 AA (foco visível, teclado, contraste dos tokens, alvo ≥ 44 px),
segurança (validação nas bordas, sem endpoint de comando/caminho livre).

## 8. Leitura obrigatória

`PLANO/contrato/openapi.yaml` (suas operações), esquema das suas tabelas,
`DESIGN.md`, `PLANO/ownership.json` e este prompt inteiro, antes de codar.

## 9. Como validar

Suba sua pilha isolada: `scripts/dev-modulo.ps1 [MODULO]` (banco próprio,
portas `[PORTAS]`, mock dos demais). Comandos exatos: `[COMANDOS DE
LINT/TIPOS/TESTES]`. Confira suas operações contra o OpenAPI e suas telas
em 360×800, 768×1024 e 1440×900, temas claro e escuro.

## 10. Definição de pronto

- [ ] Lint e tipos limpos; testes unitários/integração passando.
- [ ] Cada `operationId` seu implementado conforme o esquema (inclusive erros).
- [ ] Telas com todos os estados; screenshots em 3 viewports sem corte/sobreposição.
- [ ] Zero erro de console; axe-core sem violação crítica/séria nas suas rotas.
- [ ] Commits pequenos na sua branch com prefixo `[[MODULO]]`; status escrito.

## 11. Segurança operacional

Windows/Docker/Git: proibido `docker system prune`, `docker compose down
-v` fora do seu projeto Compose, matar processo que não iniciou, usar
porta fora do seu bloco, `push`, `reset --hard`, `clean -fdx`, rebase da
main, merge na main, `--force`.

## 12. Regras de parada e pedido de mudança

Pare e avise se o preflight divergir ou o contrato for insuficiente/
contraditório de forma bloqueante. Não bloqueante: escreva
`PLANO/pedidos/[MODULO]-NN.md` (modelo `pedido-de-mudanca.md`), siga com a
melhor alternativa dentro do contrato e registre no status.

## 13. Retomada

Se este prompt for reenviado num chat novo: detecte branch, worktree e
`PLANO/status/[MODULO].md` e `PROGRESSO-[MODULO].md` existentes, confira
no disco as tarefas `[x]` e continue da primeira pendente.
Não refaça nem apague trabalho já commitado.

## 14. Relatório

Escreva **só** `PLANO/status/[MODULO].md` (modelo `status-modulo.md`): o
que fez, o que não fez, comandos e saídas reais, divergências, pedidos de
mudança — observado, inferido e não verificado separados.
**Não faça merge na main.** Quem integra é o chat final.
