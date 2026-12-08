# CHANGELOG — Skill Módulos (orquestrador-sistemas-web)

## v2.3 — 2026-12-08 · modo automático OpenBot

Motivo: colar 3 a 8 prompts na mão, um por chat, é o atrito que sobra
depois do plano aprovado. Com consentimento, o disparo vira
automático nos agentes do OpenBot — sem automatizar aba de navegador
e sem afrouxar nenhuma trava da skill.

- **Novo `scripts/disparar_openbot.py`** (só stdlib): lê o `PLANO/`,
  descobre o pool pela CLI oficial do OpenBot (`list --json`) e
  executa em ondas — fundação sozinha, módulos em paralelo (um agente
  por módulo; agentes insuficientes enfileiram em lotes), final por
  último. `agent new-chat` antes de cada disparo (contexto limpo),
  prompt via stdin, `--id` estável por hash (retry idempotente),
  `--dry-run`, `--agentes`, `--timeout`, `--max-paralelo` e resumo
  `--json`. Gate entre ondas: exit 0 e, havendo arquivo em
  `PLANO/status/`, marca de conclusão (sem arquivo, aviso e segue só
  pelo exit). Exit 3 (agente esperando pessoa) para tudo e reporta,
  sem responder pelo usuário. Nunca lê token nem arquivo interno do
  OpenBot — só a CLI oficial.
- **Nova `references/12-modo-automatico-openbot.md`**: setup único do
  pool (a CLI não cria agentes; "Local scripts" ligado manualmente em
  cada agente), fluxo de ondas/gates, limites (30 mensagens/hora por
  agente, timeout, exit 3), segurança (agentes têm acesso amplo;
  contrato/ownership/preflight são as travas; nunca disparar sem
  `aprovado` + validador verde) e fallback manual.
- **Novo `scripts/testes/testar_disparador.py`** com CLI falsa:
  dry-run não dispara, ordem de ondas com paralelismo real, new-chat
  antes de cada run, exit 3 para sem disparar o final, pool pequeno
  enfileira, gate de status sem conclusão segura a onda seguinte.
- **Fluxo**: SKILL.md ganha o passo opcional 5b/7 no Estado B (só com
  consentimento no plano aprovado); PROMPT-ATIVACAO oferece o modo
  automático como padrão perguntado na entrevista; COMO-USAR explica
  em linguagem simples; modo manual intacto como padrão e fallback.
- **`scripts/validar_skill.py`** passa a exigir disparador, teste,
  referência 12 e menções; anti-contaminação mantida (OpenBot/Codex
  são ferramentas genéricas permitidas).

## v2.2 — 2026-12-07 · trava anti-vestígio + GitHub/backup

Motivo: sistema novo não pode colidir com vestígio de sistema anterior
na mesma máquina, e a skill merece backup versionado. Sem mudar o
fluxo aprovado nem exigir reteste com sistema novo.

- **Novo `scripts/preflight_destino.py`** (só stdlib, somente leitura):
  dado destino, porta e slug, reprova destino com conteúdo (listando o
  que há), porta já escutando em `127.0.0.1` e container/volume com o
  nome já existente; Docker ausente/parado vira aviso "não verificado".
  Saída legível ou `--json`; exits 0/2/3/4/5 por tipo de falha.
- **Integração no fluxo**: SKILL.md manda rodar o preflight na fase 1/3
  (antes de apresentar o plano) e o template do Prompt 00 repete a
  trava antes de criar qualquer arquivo; referência 04 ganha seção
  anti-vestígio entre sistemas (pasta/porta/nome/chat novo); COMO-USAR
  explica em linguagem simples. Ocupado = parar, avisar e sugerir
  alternativa; nunca sobrescrever.
- **Novo `scripts/testes/testar_preflight.py`**: destino
  inexistente/vazio ok, com arquivo reprova, porta livre ok, porta
  ocupada reprova, `--json` e uso inválido.
- **`scripts/validar_skill.py`** passa a exigir o preflight, seu teste,
  as menções no fluxo, `LICENSE` e `.gitignore`.
- **Preparação GitHub/backup**: `LICENSE` MIT, `.gitignore`
  conservador (temporários/caches/`.env`/logs; fixtures versionadas),
  README com instalação a partir do clone. Nenhum segredo, nenhum
  caminho pessoal além do caminho intencional da skill, nenhum
  vestígio — a trava anti-contaminação continua valendo.

## v2.1 — 2026-12-07 · padrão limpo / anti-contaminação

Motivo: a skill precisa estar em padrão genérico e reutilizável, sem
vestígio de nenhum sistema, projeto, pessoa ou ferramenta de usos
anteriores, para receber novas utilizações sem vazar requisitos alheios.

- Exemplos, cenários, templates e fixtures generalizados para nomes
  neutros e fictícios (`sistema-exemplo`, `modulo-a` a `modulo-d`);
  nenhum nicho específico resta nos exemplos.
- Regra explícita de padrão limpo no `SKILL.md` e nos três templates de
  prompt: cada uso começa do briefing atual + contrato gerado; exemplos
  e fixtures nunca são fonte de requisitos.
- `scripts/validar_skill.py` ganhou trava anti-contaminação: reprova se
  qualquer arquivo da skill (inclusive fixtures; única exceção é o
  próprio validador, que lista os termos) contiver nome de sistema,
  projeto, pessoa, pacote ou ferramenta específica anterior, ou exemplo
  de nicho específico. Também exige a regra de padrão limpo no SKILL.md
  e nos templates.
- Hashes das fixtures regenerados após a generalização; suíte de testes
  do validador de plano continua com os mesmos resultados.

## v2 — 2026-12-07 · núcleo cognitivo ("super inteligente")

Motivo: a v1 tinha o anti-conflito multichat forte, mas o "como pensar"
estava implícito. A v2 embute explicitamente os comportamentos de
engenharia que fazem um modelo forte render o máximo — sem depender de
nenhum outro pacote e sem perder a independência.

### Auditoria da v1 (honesta)

**Já tinha de inteligente:** fases com gate de aprovação exata; contrato
congelado com hash; ownership sem sobreposição verificado por script;
13 mecanismos anti-conflito; preflight e retomada idempotente; pedido de
mudança em vez de editar contrato; QA final com evidência em arquivo e
revisão visual honesta; observado/inferido/não verificado; nenhuma versão
fixa de tecnologia; divulgação progressiva (SKILL.md enxuto + referências).

**Faltava:**

- Núcleo cognitivo explícito (como pensar antes/durante/depois).
- Ciclo de engenharia dentro de cada chat gerado (o módulo só tinha
  missão + validação, sem explorar/planejar/revisar o próprio diff).
- Tarefas atômicas e arquivo PROGRESSO por módulo ([x] só após validar).
- Baseline antes de mexer e diagnóstico forense no integrador
  (reproduzir → causa raiz com evidência → menor diff → regressão).
- Revisão adversarial do próprio plano antes de apresentar; premortem.
- Gestão de contexto como regra (ler só o necessário, resumo em arquivo).
- Calibração de incerteza, hipóteses concorrentes/falsificação e
  critérios claros de parar-e-perguntar vs decidir sozinho.
- Autovalidação da própria skill e cenários de avaliação de comportamento.

### O que mudou

- **Novo `references/00-nucleo-cognitivo.md`** — o cérebro da skill:
  problema real vs pedido literal, explorar antes de opinar, hipóteses
  concorrentes, autoverificação como regra nº 1, ciclo
  EXPLORE→PLAN→IMPLEMENT→VERIFY→REVIEW→DELIVER, decomposição atômica/
  PROGRESSO, decisão reversível vs irreversível + ADR + premortem + score,
  revisão adversarial, loop de autocorreção (máx. 3 tentativas por
  abordagem, sem mascarar erro), gestão de contexto, calibração, quando
  parar e perguntar, anti-padrões. Com o aviso honesto: skill não cria
  inteligência do nada; amplifica o modelo com processo, contexto certo
  e verificação.
- **`SKILL.md`** manda ler o núcleo em toda fase e embuti-lo nos prompts;
  Estado A ganha EXPLORE explícito, revisão adversarial + premortem do
  plano antes de apresentar; critérios de aceite ampliados.
- **Templates 00/módulo/final** ganham seção "Ciclo de engenharia" com
  baseline, autoverificação, PROGRESSO atômico, loop de autocorreção e
  revisão do próprio diff; o final ganha diagnóstico forense por defeito
  (reprodução, causa raiz, menor diff, teste de regressão, sem suppress).
- **`scripts/validar_plano.py`** agora reprova prompt gerado sem ciclo de
  engenharia, autoverificação ou PROGRESSO (fixtures atualizadas).
- **Novo `scripts/validar_skill.py`** — a skill valida a si mesma:
  frontmatter/description, tamanho, referências 00–11 citadas, caminhos
  citados existentes, templates com o núcleo, nenhuma dependência externa
  imposta, nenhuma versão fixa óbvia de tecnologia.
- **Novo `examples/cenarios-de-avaliacao.md`** — cenários de comportamento
  esperado (avaliação, não evidência de execução).
- README, COMO-USAR e FONTES atualizados (práticas Anthropic/Claude Code
  de contexto, autoverificação e sessões paralelas com worktrees).

## v1 — 2026-12-07 · criação

Skill independente em `C:\Skill_Modulos`: entrevista → pesquisa → plano
mestre com contrato congelado → `aprovado` → 3–8 micro-prompts (fundação,
módulos em paralelo isolados, final integrador/QA que abre o sistema,
verifica visualmente e entrega pronto para uso real). Painel sem login em
Docker, desktop + mobile. Validador de plano com testes (válido passa;
sobreposição, porta duplicada, hash divergente e seção ausente reprovam).
