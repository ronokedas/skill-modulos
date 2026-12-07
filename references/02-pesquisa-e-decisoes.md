# 02 — Pesquisa e decisões (Fase 2, Estado A)

Pesquise em **fontes primárias** (documentação oficial) e registre cada
fonte com URL e data no plano. O que não confirmar: `não verificado`.
**Nenhuma versão fixa escrita à mão**: verifique a versão estável atual no
dia (registro de pacotes, tags oficiais do Docker Hub, documentação) e
registre como foi verificada.

## Pesquisa do nicho

- Como são os melhores produtos desse nicho: telas esperadas, métricas que
  importam, vocabulário correto, densidade de informação típica.
- O que usuários reais valorizam e do que reclamam.
- Referências visuais do nicho e anti-referências (alimenta o design brief,
  referência 08). Registre as referências; não copie layout proprietário.

## Matriz de decisão de stack

Justificativa escrita por decisão: **ADR de 5–10 linhas** (contexto,
decisão, alternativas, consequência). Hipóteses iniciais abaixo não são
dogma; desvio exige justificativa.

**Frontend** — React + TypeScript + Vite como SPA (painel sem login e sem
SEO raramente precisa de SSR); Tailwind CSS na versão estável atual;
primitivas acessíveis estilo shadcn/ui (Radix ou Base UI) **copiadas** para
o projeto; TanStack Query (dados), TanStack Router (rotas), TanStack Table
(tabelas), React Hook Form + Zod (formulários/validação); biblioteca de
gráficos adequada ao nicho; animação leve. Next.js ou TanStack Start só se
o plano justificar SSR de verdade.

**Backend** — escolha entre:
- (A) TypeScript com framework HTTP leve + Zod + ORM/query builder tipado;
- (B) Python com FastAPI + Pydantic + SQLAlchemy + Alembic.
Critérios: nicho de dados/analytics/IA favorece Python; tipos
compartilhados e tempo real favorecem TypeScript. **OpenAPI é a fonte da
verdade**; o cliente tipado do frontend é gerado dele, nunca escrito à mão.

**Banco** — PostgreSQL com versão principal fixada (tag verificada no dia).
SQLite só se o sistema for realmente pequeno e monousuário, com justificativa.
Redis/Valkey, fila de tarefas e WebSocket **só se justificados**; prefira
SSE a WebSocket quando o fluxo for só servidor → cliente.

**Serviço de entrada** — um container web (nginx ou Caddy **do próprio
projeto**) serve o frontend e faz proxy de `/api` para o backend: mesma
origem, sem CORS, funciona bem no celular via rede local.

## Convenções a decidir já nesta fase

- Erros em `application/problem+json`; paginação, ordenação e filtros com
  formato único; datas em UTC no banco/API e exibição local.
- IDs (UUID ou inteiro, justificado); tabelas com prefixo do módulo;
  rotas `/api/<modulo>/...`.
- Nomes: slug do projeto, blocos de portas, projeto Compose por módulo.

## Saída da fase

Decisões justificadas (ADRs), versões verificadas com fonte/data ou
`não verificado`, convenções e referências do nicho — tudo pronto para o
plano mestre (referência 03) congelar no contrato.
