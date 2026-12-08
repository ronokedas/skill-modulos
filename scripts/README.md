# Scripts da skill

Somente biblioteca padrão do Python 3. Windows 11: `python` ou `py`.
Sem Python na máquina: faça as mesmas verificações manualmente e diga isso
no relatório — nunca finja ter rodado o script.

## `gerar_hash_contrato.py`

```powershell
python C:\Skill_Modulos\scripts\gerar_hash_contrato.py C:\Sistemas\meu-sistema\PLANO
```

Calcula o hash determinístico de `PLANO\contrato\` e grava
`PLANO\CONTRATO.sha256`. Rode depois de congelar o contrato e antes de
gerar os prompts (cada prompt carrega esse hash e o confere no preflight).

## `preflight_destino.py`

```powershell
python C:\Skill_Modulos\scripts\preflight_destino.py --destino C:\Sistemas\meu-sistema --porta 8317 --nome meu-sistema
python C:\Skill_Modulos\scripts\preflight_destino.py --destino C:\Sistemas\meu-sistema --porta 8317 --nome meu-sistema --json
```

Trava anti-vestígio, somente leitura (não cria nem apaga nada): destino
inexistente ou vazio, porta livre em `127.0.0.1` e — com Docker
disponível — nenhum container/volume com o slug. Rode antes de
apresentar o plano e de novo no Prompt 00. Reprovou: pare, avise o
usuário e sugira alternativa; nunca sobrescreva sistema anterior.
Docker ausente/parado vira aviso "não verificado", sem reprovar.

Códigos de saída: `0` ok · `2` destino ocupado · `3` porta ocupada ·
`4` conflito de nome no Docker · `5` uso inválido.

## `disparar_openbot.py`

```powershell
python C:\Skill_Modulos\scripts\disparar_openbot.py C:\Sistemas\meu-sistema --dry-run
python C:\Skill_Modulos\scripts\disparar_openbot.py C:\Sistemas\meu-sistema --agentes "Skill-00,Skill-01,Skill-02"
```

Modo automático OpenBot (referência 12): dispara os prompts do
`PLANO\` nos agentes do pool em ondas — fundação sozinha, módulos em
paralelo (um agente por módulo; pool menor enfileira em lotes), final
por último — só pela CLI oficial do OpenBot, com `new-chat` antes de
cada prompt, `--id` estável (retry idempotente) e gate de status
entre ondas. Só rode com o `aprovado` do usuário, consentimento para
o modo automático no plano e `validar_plano.py` verde; `--dry-run`
primeiro, sempre. Caminho da CLI por `--cli`/env `OPENBOT_CLI`
(padrão: instalação do OpenBot no Windows); Node por
`--node`/env `OPENBOT_NODE`.

Códigos de saída: `0` tudo concluído · `1` turno falhou · `2`
uso/estrutura · `3` agente esperando pessoa (pare e reporte, nunca
responda pelo usuário) · `4` timeout da espera · `5` OpenBot
inacessível/agente não encontrado · `6` gate de status reprovado.

## `validar_plano.py`

```powershell
python C:\Skill_Modulos\scripts\validar_plano.py C:\Sistemas\meu-sistema\PLANO
python C:\Skill_Modulos\scripts\validar_plano.py C:\Sistemas\meu-sistema\PLANO --json
```

Verifica o `PLANO\` antes da entrega dos prompts: ownership sem
sobreposição (módulos entre si e com compartilhados), branch/worktree/
projeto Compose/portas únicos, portas em 1024–65535 sem colisão, cada
`operationId` e tabela em exatamente um módulo (com cobertura do
`contrato\openapi.yaml` quando existir), 3–8 prompts, cada prompt com as
seções obrigatórias e o hash correto, nenhum prompt de módulo autorizando
editar arquivo compartilhado.

Códigos de saída: `0` ok · `2` estrutura/JSON · `3` ownership/sobreposição ·
`4` unicidade/portas · `5` contrato · `6` prompts/hash.

Estrutura esperada do `PLANO\`: `ownership.json`, `contrato\` (com
`openapi.yaml`), `CONTRATO.sha256`, `prompts\*.md`, `status\`, `pedidos\`.
Formato do `ownership.json`: ver `templates\ownership.json.exemplo`.

## `validar_skill.py`

```powershell
python C:\Skill_Modulos\scripts\validar_skill.py
```

A skill valida a si mesma: frontmatter/description, SKILL.md enxuto,
referências 00–12 presentes e citadas, caminhos citados existentes,
templates com ciclo de engenharia/autoverificação/PROGRESSO, nenhuma
dependência externa imposta e nenhuma versão fixa óbvia de tecnologia.
Rode depois de editar qualquer arquivo da skill.

## Testes

```powershell
python C:\Skill_Modulos\scripts\testes\rodar_testes.py
python C:\Skill_Modulos\scripts\testes\testar_preflight.py
python C:\Skill_Modulos\scripts\testes\testar_disparador.py
```

`rodar_testes.py` prova que o plano válido de exemplo passa e que cada
plano inválido (sobreposição, porta duplicada, hash divergente, seção
ausente) reprova. `testar_preflight.py` prova destino vazio/inexistente
ok, destino com arquivo reprovando, porta livre ok e porta ocupada
reprovando. `testar_disparador.py` usa uma CLI falsa do OpenBot e prova
dry-run sem disparo, ordem de ondas com paralelismo, new-chat antes de
cada run, exit 3 parando sem disparar o final, pool pequeno
enfileirando e gate de status segurando a onda seguinte.
