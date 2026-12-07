# 06 — Padrão backend

Vale para fundação (base) e módulos (domínio), conforme a stack decidida
na referência 02. OpenAPI é a fonte da verdade do contrato.

- Endpoints `/health` (processo vivo) e `/ready` (dependências prontas,
  ex.: banco). Healthcheck do Docker usa `/health`; orquestração, `/ready`.
- Logs estruturados com `request_id` em toda requisição; sem dado sensível
  em log.
- Erros no formato `application/problem+json`, com código estável e
  mensagem em pt-BR para o usuário final quando aplicável.
- Validação de entrada em **toda** borda (corpo, query, caminho, upload);
  saída também validada contra o esquema do contrato.
- Paginação obrigatória em listas; ordenação e filtros no formato único
  definido no contrato. Índices justificados pelas consultas reais;
  atenção a N+1 nas rotas principais.
- Migrações versionadas e reversíveis, por módulo com prefixo próprio,
  descobertas automaticamente (referência 04, mecanismo 4).
- Transação onde há mais de uma escrita relacionada. Encerramento gracioso
  (termina requisições em andamento, fecha conexões).
- Documentação da API em `/api/docs`, gerada do OpenAPI.
- **Trilha de auditoria das mutações** (o quê, quando, IP, user-agent —
  sem identidade de usuário, pois não há login) e opção `READ_ONLY=true`
  que bloqueia escrita.
- Registro de módulos por autodescoberta; rotas sob `/api/<modulo>/...`;
  tabelas com prefixo do módulo; datas em UTC.
- Testes unitários e de integração contra banco real em container (não
  mock de banco para o que é regra de persistência).
- Nenhum endpoint executa comandos do sistema nem lê caminho arbitrário
  (referência 09).

## Formato de lista e erro (exemplo de convenção do contrato)

- Lista: `{ "itens": [...], "total": N, "pagina": 1, "porPagina": 20 }`,
  ordenação por parâmetro validado contra allowlist de campos.
- Erro `problem+json`: `type`, `title`, `status`, `detail` em pt-BR e
  `request_id` para cruzar com o log.
- Criação devolve o recurso criado; exclusão lógica quando o domínio pede
  histórico (decisão registrada no plano, não improviso do módulo).

## Verificação

- Cada `operationId` testado no caminho feliz e nos erros previstos.
- Consulta das rotas principais inspecionada (índice usado, sem N+1).
- Migração sobe e desce em banco descartável antes da entrega.
