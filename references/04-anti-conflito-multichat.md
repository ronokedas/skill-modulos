# 04 — Arquitetura anti-conflito multichat (o coração da skill)

Os chats não conversam; compartilham só o disco. Imponha **todos** os 13
mecanismos abaixo nos prompts gerados. Nenhum depende de boa vontade:
cada um tem verificação objetiva (preflight, validador ou merge).

1. **Worktree por módulo.** Após o commit da fundação, cada módulo trabalha
   em `git worktree` próprio em `<projeto>/.worktrees/<modulo>` (pasta
   ignorada pelo Git, dentro do projeto autorizado), branch
   `modulo/<nome>`. Elimina colisão no disco; edição indevida aparece no
   merge, nunca como sobrescrita silenciosa.
2. **Propriedade exclusiva de arquivos** em `PLANO/ownership.json`: globs
   que cada módulo pode criar/editar. Sem sobreposição. Tudo o mais é
   proibido.
3. **Arquivos compartilhados só da fundação e do final**: manifestos e
   lockfiles, `docker-compose*.yml`, Dockerfiles, `.env.example`, configs
   de raiz, índice de rotas, índice de migrações, tokens de design, CSS
   global, navegação, i18n raiz. A lista é gerada no plano.
4. **Registro por autodescoberta**: backend carrega `modules/<nome>/` por
   varredura; frontend coleta `features/<nome>/` (rotas, menu, permissões)
   por glob de importação; migrações/seeds por módulo com prefixo próprio;
   rotas sob `/api/<modulo>/`. Módulo se conecta sem editar arquivo alheio.
5. **Dependências pré-instaladas.** A fundação instala tudo do contrato.
   Módulo não altera manifesto nem lockfile. Precisa de pacote novo?
   Escreve **pedido de mudança** (`PLANO/pedidos/<modulo>-NN.md`), segue com
   a melhor alternativa dentro do contrato; o integrador decide.
6. **Contrato congelado com hash** (`PLANO/CONTRATO.sha256`). Mudar o
   contrato é proibido; divergência vira pedido de mudança. Bloqueante:
   o chat **para e avisa o usuário**.
7. **Status próprio**: cada chat escreve só em `PLANO/status/<modulo>.md`,
   nunca em arquivo compartilhado.
8. **Isolamento de execução**: projeto Compose próprio
   (`docker compose -p <slug>-<modulo>`), bloco de portas próprio, banco
   próprio. A fundação entrega `scripts/dev-modulo.ps1 <modulo>` que sobe
   pilha mínima isolada (banco + backend do módulo + mock dos demais).
   Proibido a módulo: `docker system prune`, `docker compose down -v` fora
   do próprio projeto, matar processo que não iniciou, porta fora do bloco.
9. **Preflight obrigatório** em todo prompt: branch, worktree, hash do
   contrato, commit/tag `fundacao`, ferramentas. Divergiu: **para e relata**.
10. **Retomada idempotente**: reenviar o mesmo prompt num chat novo detecta
    status e branch existentes e continua do último checkpoint, sem
    refazer nem apagar trabalho.
11. **Git seguro**: commits pequenos só na própria branch, prefixo
    `[modulo]`. Proibido: `push`, `reset --hard`, `clean -fdx`, rebase da
    main, merge na main, `--force`.
12. **Integração em ordem controlada**: o final faz merge de um módulo por
    vez (`--no-ff`) e roda testes após cada merge. Em conflito, preserva
    primeiro o contrato, depois reaplica a intenção da funcionalidade.
13. **Contratos semânticos**: merge limpo não prova que as partes combinam.
    O final roda testes de contrato contra o OpenAPI, E2E e verificação de
    que cada `operationId` está implementado e consumido.

## Anti-vestígio entre sistemas (não só entre chats)

O conflito também existe entre o sistema novo e os anteriores na mesma
máquina. A skill em si é padrão limpo e não guarda nada de usos
anteriores; o vestígio mora onde o usuário deixou: pasta do sistema
antigo, container/volume ainda existentes, porta ainda escutando e
contexto de chat reutilizado. Regras:

- **Pasta nova e vazia** (ou inexistente) para cada sistema; destino com
  conteúdo nunca é sobrescrito.
- **Porta e slug únicos na máquina**, não só dentro do plano: conferir
  porta livre em `127.0.0.1` e container/volume com o nome antes de
  apresentar o plano e de novo no Prompt 00, com
  `scripts/preflight_destino.py`. Reprovou: parar, avisar o usuário e
  sugerir alternativa — quem decide apagar sistema antigo é ele.
- **Chat novo para sistema novo**: reutilizar chat antigo mistura
  contexto e requisitos; cada sistema começa em conversa limpa, e cada
  módulo no seu chat.
- Sistema antigo mantido de propósito não atrapalha o novo, desde que
  pasta, porta, slug, container e volume sejam diferentes.

## Verificação objetiva

- Antes da entrega do pacote: `scripts/validar_plano.py` reprova
  sobreposição de globs, branch/worktree/Compose/porta duplicados,
  `operationId`/tabela fora de exatamente um módulo, prompt sem seção
  obrigatória ou com hash divergente.
- Em cada chat: preflight (mecanismo 9) e definição de pronto verificável.
- No final: mecanismos 12 e 13 com evidência em `RELATORIO/`.
