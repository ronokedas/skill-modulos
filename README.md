# Skill Módulos — Orquestrador de Sistemas Web

Super skill **individual e independente** para criar qualquer sistema web
completo, do início ao fim, usando micro-prompts executados em chats
paralelos — sem um chat interferir ou conflitar com o outro — e um prompt
final que integra tudo, verifica, corrige, abre o sistema, confere
visualmente e entrega 100% pronto para uso real.

Não depende de nenhum outro pacote, pasta ou repositório. Vive sozinha
em `C:\Skill_Modulos` (ou na pasta onde você clonar — ver "Instalação").

## v2.3 — modo automático OpenBot (disparo sem colar prompt)

Com o consentimento no plano aprovado, depois do "aprovado" a IA
dispara os prompts sozinha nos agentes do OpenBot
(`scripts/disparar_openbot.py`, só pela CLI oficial): fundação
sozinha, módulos em paralelo (um agente por módulo), final por
último, contexto limpo antes de cada prompt e gate de status entre
ondas. Agente esperando pessoa = para e avisa, nunca responde por
você. Sem pool pronto ou sem consentimento, o modo manual de colar
prompts continua igual. Detalhe em
`references/12-modo-automatico-openbot.md`.

## v2.2 — trava anti-vestígio + pronta para GitHub/backup

Antes de apresentar o plano e de novo na fundação, a skill roda
`scripts/preflight_destino.py`: confere pasta de destino vazia, porta
livre e nenhum container/volume com o nome do sistema novo. Algo
ocupado por sistema anterior = parar, avisar e sugerir alternativa,
nunca sobrescrever. A pasta também está preparada para versionar no
GitHub como backup (`LICENSE` MIT, `.gitignore` conservador), sem
segredo nem vestígio dentro.

## v2.1 — padrão limpo, pronta para novas utilizações

Skill genérica e reutilizável: nenhum vestígio de sistema, projeto ou
ferramenta anterior; exemplos e fixtures são fictícios e neutros
(`sistema-exemplo`, `modulo-a`...). O autovalidador reprova qualquer
contaminação desse tipo. Cada sistema novo começa só do briefing atual.

## v2 — o cérebro da skill (núcleo cognitivo)

A v2 embute **como pensar**, não só o que fazer: entender o problema
real, explorar antes de opinar, hipóteses concorrentes, autoverificação
como regra nº 1 (toda afirmação importante precisa de um teste que pode
falhar), ciclo EXPLORE → PLAN → IMPLEMENT → VERIFY → REVIEW → DELIVER em
cada chat, tarefas atômicas com PROGRESSO, revisão adversarial do próprio
plano/código, premortem, gestão de contexto e calibração de incerteza.
Detalhe em `references/00-nucleo-cognitivo.md`; histórico em `CHANGELOG.md`.

Honestidade: skill não cria inteligência do nada nem vende milagre. Ela
amplifica o modelo com processo, contexto certo e verificação — o mesmo
modelo erra muito menos quando é obrigado a explorar, planejar, provar e
revisar o próprio trabalho.

## Como usar (5 passos)

1. Abra um chat novo com acesso ao seu PC e cole o conteúdo de
   `PROMPT-ATIVACAO.txt` (automático ou manual) e `PROMPT-ATIVACAO-MANUAL.txt`, descrevendo no final, com suas palavras, o sistema que você
   quer e o que ele tem que fazer.
2. Responda à entrevista (pode responder "padrão" no que concordar) e
   revise o plano mestre que a IA apresentar. Nada é construído ainda.
3. Se estiver bom, responda exatamente: `aprovado`
4. A IA gera a pasta `PLANO/` no projeto e os prompts. Rode o **Prompt 00
   (fundação) sozinho** num chat. Depois abra **um chat por módulo** e cole
   um prompt em cada um — eles rodam ao mesmo tempo sem colidir.
5. Quando todos os módulos terminarem, cole o **prompt final** num chat
   novo. Ele integra, testa, corrige, abre o sistema, verifica visualmente
   e entrega o veredito e o sistema pronto.

Passo a passo detalhado, em linguagem simples: `COMO-USAR.md`.

## Instalação (a partir do clone)

Requisitos: Windows 11, Python 3 (scripts da skill, só biblioteca
padrão), Docker Desktop para os sistemas criados e um agente de IA com
acesso local ao PC.

```powershell
git clone <URL-DO-REPOSITORIO> C:\Skill_Modulos
python C:\Skill_Modulos\scripts\validar_skill.py
python C:\Skill_Modulos\scripts\testes\rodar_testes.py
python C:\Skill_Modulos\scripts\testes\testar_preflight.py
python C:\Skill_Modulos\scripts\testes\testar_disparador.py
```

Se clonar para outra pasta, troque o caminho `C:\Skill_Modulos` pelo
caminho real em `PROMPT-ATIVACAO.txt` (e use esse caminho ao citar os
scripts). Nada mais precisa de ajuste: a skill não guarda estado, não
tem segredo e não depende de nenhum outro pacote.

## O que o sistema criado é

- Painel web **sem login**, em **Docker** (sobe com um comando/script).
- Desktop primeiro, **compatibilidade máxima com celular**.
- Design profissional feito sob medida para o nicho (nada de visual
  genérico de template).
- Segurança tratada com seriedade justamente por não ter login: por padrão
  só abre no seu próprio PC.

## Estrutura desta pasta

```text
C:\Skill_Modulos\
├── SKILL.md                  a skill em si (mapa de fases e gates)
├── README.md                 este arquivo
├── COMO-USAR.md              passo a passo para você
├── PROMPT-ATIVACAO.txt       micro-prompt pronto para colar num chat novo
├── references\               o conhecimento detalhado (00 núcleo a 12 + FONTES)
├── templates\                modelos dos prompts gerados (00, módulo, final…)
├── scripts\                  validadores (plano e a própria skill) + hash + testes
├── examples\                 exemplo ilustrativo + cenários de avaliação
├── LICENSE                   licença MIT
├── .gitignore                temporários fora do Git (conservador)
└── CHANGELOG.md              o que mudou em cada versão e por quê
```

## Regras de ouro

- Os chats não conversam entre si: coordenação só por arquivos no disco
  (contrato congelado com hash, ownership exclusivo, status por módulo) e
  isolamento (worktree, branch, portas e Docker próprios por módulo).
- Só `aprovado` libera a geração dos prompts; a skill em si nunca constrói
  o sistema — quem constrói são os chats dos prompts (colados por você
  ou, com seu consentimento, disparados nos agentes do OpenBot).
- Nenhuma versão de tecnologia é fixada na skill: a IA verifica as versões
  estáveis no dia do uso.
