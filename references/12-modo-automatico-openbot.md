# 12 — Modo automático OpenBot (disparo sem colar prompt)

O modo manual continua existindo e é o padrão: o usuário cola cada
prompt num chat. O **modo automático** é a alternativa em que, depois
do `aprovado` e do `validar_plano.py` verde, um script dispara os
prompts sozinho nos agentes do OpenBot — fundação, módulos em
paralelo, final — e o usuário só acompanha e recebe o resultado.

Quem dispara é `scripts/disparar_openbot.py`, falando com o OpenBot
**somente pela CLI oficial** dele (recurso "Local scripts"). Nunca leia
token, arquivo de automação ou banco interno do OpenBot diretamente:
se a CLI oficial não expõe, não é caminho suportado.

## Setup único do pool (feito uma vez, pelo usuário)

A CLI **não cria agentes**. Antes do primeiro uso automático, o
usuário cria uma única vez, na interface do OpenBot, um pool de
agentes trabalhadores e deixa pronto:

1. Criar de 3 a 8 agentes (sugestão de nomes: `Skill-00` a `Skill-07`),
   provedor **Codex** (plano do usuário) ou outro provedor forte de
   código que ele já pague. Modelo local pequeno não é recomendado
   para construir módulo: ele vira o gargalo de qualidade.
2. Em **cada** agente: Configurações do agente > Permissions > ligar
   **"Local scripts"**. Vem desligado por padrão e o agente não pode
   ligar para si mesmo — é decisão manual do dono, de propósito.
3. Confirmar que a CLI responde: `list --json` precisa listar o pool.

Sem esse setup, o disparador para com exit 5 e a entrega cai para o
modo manual. Nunca prometa modo automático sem confirmar o pool.

## Como o disparo funciona (ondas e gates)

```powershell
python C:\Skill_Modulos\scripts\disparar_openbot.py C:\Sistemas\meu-sistema --dry-run
python C:\Skill_Modulos\scripts\disparar_openbot.py C:\Sistemas\meu-sistema --agentes "Skill-00,Skill-01,Skill-02"
```

1. **Descoberta**: `list --json` na CLI oficial; `--agentes` limita o
   pool aos nomes dados (nome inexistente = erro, não chute).
2. **Onda 0 — fundação** (`00-*`): um agente, sozinho.
3. **Onda 1 — módulos**: um agente por módulo, em paralelo (teto
   `--max-paralelo`, padrão 5). Menos agentes que módulos = lotes
   enfileirados, nunca dois módulos no mesmo agente ao mesmo tempo.
4. **Onda 2 — final** (`*-final*`): um agente, sozinho, só com todos
   os módulos concluídos.
5. Antes de cada disparo: `agent new-chat <agente>` — contexto limpo
   a cada prompt (o setup do agente fica; a conversa anterior, não).
   É o equivalente automático do "chat novo" do modo manual e da
   trava anti-vestígio de contexto.
6. Disparo: `run <agente> - --wait --timeout <cfg> --id <estável>
   --json`, prompt inteiro via stdin. O `--id` é hash de nome +
   conteúdo: rodar o disparador de novo após uma parada é retry
   idempotente, não trabalho duplicado.
7. **Gate entre ondas**: exit 0 da CLI **e**, se existir arquivo de
   status do prompt em `PLANO/status/`, marca de conclusão nele
   ("Estado: concluído"). Status existente sem conclusão reprova o
   gate (exit 6) e a onda seguinte não dispara. Sem arquivo de
   status, o disparador avisa no log e segue só pelo exit — exit 0
   prova que o turno terminou, não que o módulo se declarou pronto;
   o aviso fica registrado para o relatório final não fingir certeza.

`--dry-run` mostra ondas, prompts e agentes sem enviar nada: rode
antes do primeiro disparo de cada sistema e mostre ao usuário.

## Limites e paradas (sem surpresa)

- **30 mensagens/hora por agente** via scripts locais. Um sistema
  inteiro usa 1 disparo por prompt, então o limite só morde em
  retries repetidos — se mordeu, espere ou use o modo manual.
- **Exit 3 = agente esperando uma pessoa.** O disparador para a onda,
  não dispara lote nem onda seguinte e reporta qual agente e o que a
  CLI devolveu. **Nunca responda pelo usuário**: ele abre o OpenBot,
  responde lá, e o disparador roda de novo (idempotente).
- **Exit 4 = timeout da espera**: o trabalho pode continuar rodando
  no OpenBot. Confira o estado lá antes de redisparar; não assuma
  que parou.
- **Exit 5 = OpenBot inacessível ou agente não encontrado**: confira
  OpenBot aberto, "Local scripts" ligado e nomes do pool.
- Timeout por turno é configurável (`--timeout 30m`, padrão `2h`):
  módulo grande demora; timeout curto demais só gera exit 4 à toa.

## Segurança — as travas continuam sendo as da skill

Agentes do OpenBot têm acesso amplo ao PC e executam sem aprovação a
cada ação. O modo automático **não** afrouxa nada desta skill; ele só
troca "usuário cola o prompt" por "script dispara o prompt":

- Nunca disparar sem o `aprovado` exato do usuário **e**
  `validar_plano.py` verde. O consentimento para o modo automático
  faz parte do plano aprovado (perguntado na entrevista); sem ele,
  entrega manual.
- Contrato congelado com hash, ownership exclusivo, preflight
  anti-vestígio e status por módulo continuam valendo dentro de cada
  prompt — são eles que impedem agente com acesso amplo de sair do
  trilho. Prompt sem essas travas não se dispara automaticamente.
- O disparador só chama a CLI oficial; nenhum token é lido, copiado
  ou impresso. Log e resumo `--json` não contêm segredo.
- Nada de push, operação remota ou exclusão fora do escopo aprovado
  continua valendo para todos os agentes disparados.

## Fallback manual (sempre disponível)

OpenBot fechado, pool sem "Local scripts", limite de mensagens ou
exit 5 persistente: volte ao modo manual sem drama — entregue a
tabela de ondas e os prompts em blocos separados (referência 11) e
diga claramente que o automático não rodou e por quê. Os prompts são
os mesmos nos dois modos; nada do plano muda.
