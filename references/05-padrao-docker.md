# 05 — Padrão Docker

Imposto pela fundação; módulos não editam Compose nem Dockerfiles.

- Compose v2, sem a chave `version`. Imagens com **tag fixa e verificada
  no dia** (nunca `latest`).
- Build multi-stage, usuário não-root, `.dockerignore`, `HEALTHCHECK` em
  todo serviço de longa duração.
- `depends_on` com `condition: service_healthy`. Migração como **serviço
  de execução única** (`service_completed_successfully`) antes do backend.
  Seeds idempotentes (rodar de novo não duplica nem quebra).
- Volumes nomeados para dados. **Não** use bind mount para `node_modules`
  no Windows. `.gitattributes` forçando LF em scripts e arquivos de
  container.
- `restart: unless-stopped`; limites de CPU/memória;
  `security_opt: [no-new-privileges:true]`; `cap_drop: [ALL]` onde viável;
  filesystem somente leitura onde viável.
- **Portas publicadas em `127.0.0.1` por padrão.** Abrir para rede local
  exige variável explícita (`BIND_ADDRESS`) e aviso de risco no `LEIA-ME`
  (sem login, quem alcança a porta controla o sistema — referência 09).
- Arquivos: `docker-compose.yml` (uso real local), `docker-compose.dev.yml`
  (hot reload) e perfil de testes E2E.
- Scripts Windows em `scripts/` do projeto: `iniciar.ps1`, `parar.ps1`,
  `status.ps1`, `backup.ps1` (dump do banco), `restaurar.ps1`, mais `.bat`
  de duplo clique para iniciar. Backup/restauração fazem parte do critério
  de pronto e são testados pelo prompt final.
- Por módulo (execução isolada): projeto Compose, portas e banco próprios
  via `scripts/dev-modulo.ps1 <modulo>` (referência 04, mecanismo 8).
- `.env` fora do Git; `.env.example` sem segredo real, completo e comentado.

## Serviços típicos

| Serviço | Papel | Porta publicada |
|---|---|---|
| `web` | frontend + proxy `/api` (mesma origem) | sim, `127.0.0.1` |
| `api` | backend | não (só rede interna) |
| `db` | PostgreSQL, volume nomeado | não (dev: bloco do módulo) |
| `migrate` | migração única, encerra ao concluir | não |
| `mock` (perfil dev) | mock do contrato p/ módulos | bloco do módulo |

## Verificação

- `docker compose config` sem erro; subida do zero com healthchecks verdes.
- Reinício (`docker compose restart`) sem perda de dados do volume.
- Build sem cache passa; imagem final sem ferramentas de build nem segredo.
- Scripts `iniciar/parar/status/backup/restaurar` testados no Windows,
  incluindo caminho com espaços.
