# Como usar — passo a passo

Você vai usar vários chats de IA como uma equipe: um planeja, vários
constroem ao mesmo tempo (cada um um módulo, sem atrapalhar o outro) e um
último confere tudo e entrega o sistema pronto. Você só cola prompts e
aprova o plano.

Cada chat trabalha com um "cérebro" embutido (núcleo cognitivo, v2):
explora antes de opinar, planeja em tarefas pequenas, prova cada
afirmação com teste que pode falhar, revisa o próprio trabalho e só
marca tarefa como feita depois de validar. Você não precisa fazer nada
disso — só aprovar o plano e colar os prompts na ordem.

## Antes de começar

- Tenha o Docker Desktop instalado e aberto no PC (o sistema final roda
  nele). Se não tiver, o chat da fundação vai avisar.
- Escolha uma pasta vazia para o sistema novo, por exemplo
  `C:\Sistemas\sistema-exemplo`.
- Use chats com acesso local ao seu PC (ferramenta de acesso local equivalente).

Sistema novo, pasta nova e chat novo: a skill não guarda nada dos
sistemas anteriores, e cada sistema vive isolado na pasta dele. Antes
de apresentar o plano (e de novo na fundação), a IA roda uma trava
automática (preflight) que confere se a pasta de destino está vazia, se a porta
escolhida está livre e se já não existe container/volume com aquele
nome — se algo estiver ocupado por um sistema anterior, ela para e te
avisa com uma alternativa, sem sobrescrever nada. Sistema antigo que
você manteve não atrapalha o novo, desde que pasta, porta e nome sejam
diferentes.

## Passo 1 — Ativar a skill (chat do plano)

1. Abra um chat novo.
2. Abra `C:\Skill_Modulos\PROMPT-ATIVACAO.txt`, copie tudo, cole no chat e
   no final dele, descreva com suas palavras o sistema que você
   quer e o que ele tem que fazer (pode ser um parágrafo simples).
3. A IA vai fazer perguntas em rodadas. Cada pergunta já vem com um padrão
   sugerido: se concordar, responda só **"padrão"**. Se preferir, peça o
   **modo rápido**: você escreve um parágrafo e ela devolve uma tabela de
   suposições para você confirmar.
4. Ela pesquisa o nicho e apresenta o **plano mestre**: telas, dados,
   tecnologia, módulos (quem faz o quê) e visual. **Nada foi construído
   ainda.** Leia com calma; peça ajustes quantas vezes quiser.
5. Quando estiver bom, responda exatamente:

   ```text
   aprovado
   ```

6. Ela gera a pasta `PLANO\` dentro do projeto e te entrega os prompts,
   numa tabela que diz a ordem. Guarde essa resposta.

## Passo 2 — Fundação (1 chat, sozinho)

Cole o **Prompt 00** num chat novo e deixe terminar. Ele cria a base:
estrutura, Docker, tela inicial, componentes compartilhados e instala tudo
que os módulos vão precisar. **Não abra os outros chats antes dele
terminar** — os módulos dependem dessa base pronta (commit/tag `fundacao`).

## Passo 3 — Módulos em paralelo (1 chat por módulo)

Abra um chat novo para cada prompt de módulo e cole um em cada um. Podem
rodar **ao mesmo tempo**: cada módulo trabalha na sua própria pasta isolada
(worktree), na sua branch, nas suas portas e no seu Docker. Um não enxerga
nem sobrescreve o trabalho do outro.

- Recomendado: no máximo 4–5 chats ao mesmo tempo num PC comum (o Docker
  consome memória). Se tiver mais módulos, rode em duas levas.
- Cada chat termina escrevendo o próprio relatório em
  `PLANO\status\<modulo>.md`. Você não precisa ler tudo: basta cada chat
  dizer que terminou sem bloqueio.

## Passo 4 — Prompt final (1 chat, por último)

Quando **todos** os módulos terminarem, abra um chat novo e cole o
**prompt final**. Ele:

1. Junta os módulos um por um, rodando testes a cada junção.
2. Sobe o sistema do zero em Docker e testa backend e frontend.
3. Abre o sistema, tira prints de todas as telas (computador e celular,
   tema claro e escuro) e verifica visualmente; corrige o que achar.
4. Entrega o veredito — `PRONTO`, `PRONTO COM RESSALVAS` ou `NÃO PRONTO` —
   com relatório, instruções de uso (`LEIA-ME.md` do projeto) e scripts
   para iniciar/parar/fazer backup.

Se ele disser que não consegue ver as imagens, ele gera uma galeria
(`RELATORIO\galeria.html`) para você olhar as telas e marca "revisão visual
humana pendente" — ele não finge que viu.

## Modo automático OpenBot (opcional — sem colar prompt)

Se você usa o OpenBot, dá para pular os passos 2 a 4 de colar prompt:
na entrevista a IA pergunta se você quer o modo automático e, com o
seu "aprovado", ela mesma dispara os prompts nos agentes do OpenBot —
fundação sozinha, módulos ao mesmo tempo, final por último — e te
avisa quando terminar. Você só precisa, uma única vez, deixar um pool
de agentes pronto no OpenBot com a permissão "Local scripts" ligada
em cada um (a IA te guia nisso na primeira vez). Se algum agente parar
pedindo uma decisão sua, ela te avisa e espera você responder no
OpenBot; ela nunca responde por você. Se o OpenBot estiver fechado ou
sem pool pronto, volta tudo ao modo manual de colar prompts, sem
perder nada.

## Se um chat parar no meio

- **Parou sem terminar:** abra um chat novo e cole **o mesmo prompt** de
  novo. Ele detecta o que já foi feito e continua de onde parou, sem
  refazer nem apagar.
- **Ele parou e avisou um bloqueio** (ex.: contrato divergente): não tente
  resolver na mão. Copie o aviso e cole no chat do plano (passo 1)
  pedindo orientação, ou anote para o prompt final — pedidos de mudança
  ficam em `PLANO\pedidos\` e o chat final decide.
- **Um módulo atrasou:** os outros podem terminar normalmente; o prompt
  final só roda quando todos acabarem.

## O que nunca fazer

- Não cole dois prompts de módulo no mesmo chat.
- Não rode o prompt final antes de todos os módulos terminarem.
- Não edite na mão os arquivos de `PLANO\contrato\` depois de gerados —
  é o contrato congelado que mantém os chats alinhados.
- Não exponha o sistema para a internet sem proteção: ele não tem login,
  então quem alcançar a porta controla o sistema. Por padrão ele só abre
  no seu PC; para usar no celular na rede de casa, siga o `LEIA-ME.md` do
  projeto e o aviso de risco dele.


> Quer fazer tudo manualmente, sem OpenBot? Use o `PROMPT-ATIVACAO-MANUAL.txt`: mesmo fluxo, mas os prompts são entregues para você colar um a um.
