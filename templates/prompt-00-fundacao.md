# Prompt 00 — Fundação · [NOME DO SISTEMA]

> Template: a skill preenche todos os campos entre colchetes ao gerar o
> prompt real em `PLANO/prompts/00-fundacao.md`. Prompt gerado não pode
> conter colchete por preencher.

## 1. Identificação e papel

Você é o chat da **fundação** do sistema [NOME] em `[PASTA DO PROJETO]`.
Roda **sozinho, primeiro**. Os chats de módulo só começam depois do seu
commit com a tag `fundacao`. Hash do contrato: `[HASH]`.

## 2. Regras comuns

- **Padrão limpo:** não importe requisitos, nomes, dados ou decisões de
  outros projetos; sua única fonte é o briefing e o contrato deste sistema.

- Trabalhe só em `[PASTA DO PROJETO]`. Preserve o que já existir; nada de
  apagar dado ou histórico.
- Sem login/autenticação. Nada de VPS, Caddy existente, firewall ou túnel.
- Não invente resultado: separe observado, inferido e não verificado.
  Sem placeholder apresentado como pronto.
- Versões: use as verificadas no plano `[VERSÕES VERIFICADAS + DATA]`;
  se algo mudou, verifique na fonte oficial e registre.
- Git: commits pequenos na branch principal do projeto. Proibido `push`,
  `reset --hard`, `clean -fdx`, `--force`.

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
- **PROGRESSO atômico:** mantenha `PROGRESSO-fundacao.md` com tarefas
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

Confira e registre: pasta correta e seu conteúdo atual; `git`, `docker`,
`docker compose`, runtime da stack e Python disponíveis (versões reais);
hash de `PLANO/contrato/` igual a `[HASH]` (recalcule e compare com
`PLANO/CONTRATO.sha256`); portas do plano livres. Divergiu em algo
essencial: **pare e relate**, não improvise.

**Trava anti-vestígio (obrigatória antes de criar qualquer arquivo):**
rode o preflight da skill —
`python [PASTA DA SKILL]/scripts/preflight_destino.py --destino
"[PASTA DO PROJETO]" --porta [PORTA PRINCIPAL] --nome [SLUG]` — e
registre a saída real. Exceção única: a pasta já contém apenas o
`PLANO/` e o `DESIGN.md` gerados para ESTE sistema (nesse caso rode
com destino temporário vazio só para porta/nome, ou confira porta e
nome manualmente e diga isso). Destino com outro conteúdo, porta
ocupada ou container/volume com o slug já existente = vestígio de
sistema anterior: **pare, avise o usuário e sugira alternativa**;
nunca sobrescreva, nunca mate processo alheio, nunca apague volume
que não é deste sistema.

## 4. Missão

1. Inicializar Git (se ainda não for repositório), `.gitignore` (inclui
   `.env`, `.worktrees/`, dependências) e `.gitattributes` (LF em scripts
   e arquivos de container).
2. Estrutura do monorepo conforme o plano: `[ESTRUTURA]`.
3. Docker completo e funcional (padrão da skill): Compose v2 sem `version`,
   tags fixas verificadas, multi-stage, não-root, healthchecks,
   `depends_on: service_healthy`, migração como serviço único, volumes
   nomeados, portas em `127.0.0.1` (`BIND_ADDRESS` para rede local),
   `docker-compose.yml` + `docker-compose.dev.yml` + perfil E2E.
4. Backend base: `/health`, `/ready`, erros `problem+json`, logs com
   `request_id`, validação nas bordas, auditoria de mutações,
   `READ_ONLY=true`, autodescoberta de `modules/<nome>/`, migração e seed
   por módulo com prefixo, docs em `/api/docs`.
5. Frontend base: shell com navegação, roteamento por autodescoberta de
   `features/<nome>/`, tokens do `DESIGN.md`/`design-tokens.json`,
   biblioteca de componentes compartilhados `[LISTA DO PLANO]`, estados
   padrão (carregando/vazio/erro/parcial/populado), PWA instalável, temas
   claro/escuro, fontes auto-hospedadas.
6. Instalar **todas** as dependências aprovadas do contrato (módulos não
   instalam nada depois).
7. Gerador de cliente tipado a partir do OpenAPI e **mock server** do
   contrato para os módulos desenvolverem isolados.
8. `scripts/dev-modulo.ps1 <modulo>` (pilha mínima isolada por módulo:
   banco + backend + mock dos demais, portas/Compose do módulo) e scripts
   `iniciar/parar/status/backup/restaurar` + `.bat` de duplo clique.
9. Segurança sem login: allowlist de `Host`/`Origin`, CORS fechado, CSP e
   cabeçalhos, limites de taxa/tamanho (detalhe no plano).
10. Testes de fumaça e commit final com tag `fundacao`.

## 5. Ownership

Você é dono de **tudo** nesta etapa, incluindo os arquivos compartilhados
listados em `PLANO/ownership.json`. Não implemente regra de negócio dos
módulos além de stubs gerados do contrato, se o plano mandar.

## 6. Como validar

Comandos exatos do plano: `[COMANDOS]`. No mínimo: subir a pilha do zero,
healthchecks verdes, shell abre em desktop e mobile (360×800 e 1440×900),
mock responde conforme o OpenAPI, validador do plano passa.

## 7. Definição de pronto

- [ ] Pilha sobe do zero com um comando/script; reinício não perde dados.
- [ ] Shell abre em desktop e mobile, temas claro/escuro, sem erro de console.
- [ ] Todas as dependências do contrato instaladas; lockfiles commitados.
- [ ] Mock do contrato e `dev-modulo.ps1` funcionam para um módulo de teste.
- [ ] Commit feito e tag `fundacao` criada; `git status` limpo.

## 8. Regras de parada

Pare e avise se: ferramenta essencial faltar, porta do plano estiver
ocupada por outro sistema, hash do contrato divergir, ou o plano se
contradizer. Não mude o contrato por conta própria.

## 9. Relatório

Escreva `PLANO/status/00-fundacao.md`: o que fez, o que não fez, comandos
rodados e saídas reais, divergências — separando observado, inferido e
não verificado. Termine avisando que os chats de módulo já podem começar.
