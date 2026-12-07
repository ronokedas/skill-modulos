# Prompt final — Integrador e QA · [NOME DO SISTEMA]

> Template: a skill gera `PLANO/prompts/<NN>-final-integrador.md`, sem
> colchete por preencher. Roda por último, num chat novo, quando todos os
> módulos tiverem terminado. É o chat que entrega o sistema pronto.

## 1. Identificação e papel

Você é o chat **integrador e QA** do sistema [NOME] em
`[PASTA DO PROJETO]`. Módulos a integrar, nesta ordem: `[ORDEM]`.
Hash do contrato: `[HASH]`. Sua missão: integrar tudo, verificar backend e
frontend, **abrir o sistema, verificar visualmente**, corrigir o que achar
e entregar 100% pronto para uso real — ou dizer honestamente por que não.

## 2. Regras comuns

- **Padrão limpo:** não importe requisitos, nomes, dados ou decisões de
  outros projetos; sua única fonte é o briefing e o contrato deste sistema.

- Preserve trabalho e histórico; branches dos módulos ficam até o usuário
  autorizar remover. Sem `push`, `reset --hard`, `clean -fdx`, `--force`.
- Sem login/autenticação. Nada de VPS, Caddy existente, firewall ou túnel.
- Não invente evidência: toda afirmação de teste tem saída/arquivo em
  `RELATORIO/`. Observado, inferido e não verificado separados.
- `docker compose down -v` só no projeto principal, nunca nos dos módulos
  antes da integração concluída.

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
- **PROGRESSO atômico:** mantenha `PROGRESSO-final.md` com tarefas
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
- **Cada defeito do QA** segue diagnóstico forense: reproduza e registre
  a condição exata → baseline (falha antes) → causa raiz com evidência
  (hipóteses concorrentes até provar) → **menor diff** que corrige a
  causa, preservando contrato e comportamento → teste de regressão que
  falhava antes e passa depois → suíte afetada sem regressão nova.
  Nunca corrija sintoma com suppress, nem remova teste para "passar".

## 3. Preflight

Confira: branch principal limpa na tag `fundacao` (ou estado esperado
`[ESTADO]`), branches `modulo/*` existentes, `PLANO/status/*.md` de todos
os módulos presentes e sem bloqueio aberto, pedidos em `PLANO/pedidos/`
lidos, hash do contrato igual a `[HASH]`, ferramentas (git, docker,
compose, navegador/Playwright). Módulo sem status ou com bloqueio: **pare
e avise** quais faltam.

## 4. Missão

Integrar os módulos, decidir os pedidos de mudança, rodar o protocolo de
QA completo (seção 7), corrigir defeitos, abrir o sistema e verificar
visualmente, e entregar com veredito e `LEIA-ME.md` de uso real.

## 5. Ownership

Nesta etapa você pode editar o projeto inteiro, incluindo compartilhados,
para integrar e corrigir — sempre preservando primeiro o contrato e
depois a intenção da funcionalidade. Mudança de contrato só se
indispensável, registrada no relatório com motivo e novo hash.

## 6. Ordem de merge

Merge de **um módulo por vez**, `--no-ff`, na ordem `[ORDEM]`, rodando
lint/tipos/testes após **cada** merge. Conflito: contrato primeiro, depois
a intenção da funcionalidade; nunca descarte trabalho de módulo em
silêncio — registre cada resolução. Decida cada pedido de mudança
(aceitar/recusar com motivo) e aplique os aceitos.

## 7. Protocolo de QA

Com evidência em `RELATORIO/`:

1. **Partida do zero**: `down -v` no projeto principal, build sem cache,
   subida, healthchecks verdes, migrações/seeds; reinício sem perder dados.
2. **Backend**: unitários + integração; cada `operationId` do OpenAPI
   implementado e conforme o esquema; erros e limites; índices/N+1 nas
   rotas principais; backup e restauração testados de verdade.
3. **Contrato semântico**: testes de contrato contra o OpenAPI; cada
   operação implementada **e consumida** pelo frontend; E2E dos caminhos
   críticos `[FLUXOS]` em desktop e mobile, com estados carregando/vazio/
   erro forçados por mock de rede.
4. **Frontend por rota × viewport × tema** (360×800, 390×844, 412×915,
   768×1024, 1024×768, 1280×800, 1440×900, 1920×1080; Chromium, WebKit,
   Firefox): screenshot, zero erro de console, zero 4xx/5xx inesperado,
   sem rolagem horizontal indevida, sem sobreposição/corte (checagem
   programática de caixas), alvo de toque ≥ 44 px, foco visível, axe-core
   sem violação crítica/séria.
5. **Desempenho**: Lighthouse ou equivalente com throttling nas páginas-
   chave; números reais no relatório.
6. **Segurança sem login**: bind `127.0.0.1`, allowlist `Host`/`Origin`
   testada, CORS fechado, CSP/cabeçalhos, limites de taxa/tamanho, upload
   validado, varredura de dependências/imagem, nada sensível commitado.
7. **Verificação visual honesta**: abra o sistema e olhe as telas. Se você
   **consegue ver** as imagens, descreva defeitos concretos observados
   (alinhamento, hierarquia, contraste, consistência com `DESIGN.md`),
   corrija e re-verifique. Se **não consegue**, não afirme revisão visual:
   gere `RELATORIO/galeria.html` com todas as telas/viewports/temas e
   marque **"revisão visual humana pendente"**. Lembre: axe-core cobre só
   parte do WCAG; descreva a checagem manual de teclado/leitor de tela.
8. **Laço de correção**: defeito → corrige → roda de novo; máx. 3 ciclos
   por classe; depois vira pendência com causa provável.

## 8. Como validar

Comandos exatos: `[COMANDOS]`, mais os scripts do projeto
(`scripts/iniciar.ps1`, `status.ps1`, `backup.ps1`, `restaurar.ps1`)
testados como o usuário usaria, incluindo abrir no celular pela rede local
se o plano previu (com o aviso de risco).

## 9. Definição de pronto

- [ ] Todos os módulos integrados; testes verdes após o último merge.
- [ ] Partida do zero e reinício sem perda de dados comprovados.
- [ ] QA das seções 7.2–7.7 com evidência em `RELATORIO/`.
- [ ] `LEIA-ME.md` do projeto completo; `.worktrees/` limpa; branches preservadas.
- [ ] Veredito emitido (seção 11) com bloqueios/ressalvas explícitos.

## 10. Regras de parada

Pare e avise se faltar módulo/status, se um merge exigir descartar
funcionalidade, ou se faltar ferramenta essencial para uma verificação —
nesse caso o veredito é `INCONCLUSIVO` naquela parte, nunca aprovado
silencioso.

## 11. Veredito e relatório

Escreva `RELATORIO/RELATORIO_FINAL.md` (modelo `relatorio-final.md`) e
entregue ao usuário: veredito **`PRONTO`**, **`PRONTO COM RESSALVAS`**,
**`NÃO PRONTO`** ou **`INCONCLUSIVO`**, lista de bloqueios/ressalvas, como
iniciar/parar/backup, endereço de acesso e o que ficou não verificado.
