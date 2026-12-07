# FONTES — referências primárias

Registradas em 2026-12-07. URLs oficiais de domínio/caminho geral,
conhecidas e estáveis. Ao usar a skill, **reconfirme no dia** o conteúdo e
as versões vigentes; o que não puder confirmar deve ser marcado
`não verificado` no plano. Nenhuma versão de tecnologia é fixada aqui.

| Tema | Fonte primária | URL | O que confirma |
|---|---|---|---|
| Agent Skills | Anthropic — Agent Skills | https://docs.anthropic.com/en/docs/claude-code/skills | Formato de skill, frontmatter (`name`, `description` dizendo o que faz e quando usar), divulgação progressiva |
| Agent Skills (repo) | Anthropic — skills | https://github.com/anthropics/skills | Exemplos oficiais de estrutura de skills |
| Boas práticas de agente | Anthropic — Claude Code (documentação) | https://code.claude.com/docs | Contexto como recurso que degrada ao encher; dar ao agente meio de verificar o próprio trabalho (testes, screenshots, lint/tipos) como prática de maior impacto; separar explorar → planejar → implementar → commit; prompts específicos com critérios de verificação; sessões paralelas com worktrees; corrigir rumo cedo; checkpoints |
| Engenharia de agentes | Anthropic — Engineering | https://www.anthropic.com/engineering | Divulgação progressiva em 3 níveis (metadata → SKILL.md → referências/scripts sob demanda); description como gatilho; scripts determinísticos para o frágil; liberdade proporcional à fragilidade; não explicar o que o modelo já sabe |
| Git worktree | Git — documentação | https://git-scm.com/docs/git-worktree | Criação/remoção de worktrees, branches, isolamento por diretório |
| Docker Compose | Docker — Compose | https://docs.docker.com/compose/ | Compose v2, `healthcheck`, `depends_on` com condições, projetos (`-p`), perfis |
| Docker (segurança) | Docker — segurança | https://docs.docker.com/engine/security/ | Usuário não-root, capabilities, `security_opt` |
| OWASP ASVS | OWASP | https://owasp.org/www-project-application-security-verification-standard/ | Requisitos verificáveis de segurança de aplicação |
| OWASP API Security | OWASP | https://owasp.org/www-project-api-security/ | Riscos de API (validação, limites, exposição) |
| WCAG 2.2 | W3C — WCAG | https://www.w3.org/TR/WCAG22/ | Critérios AA, alvo de toque, foco, contraste |
| Playwright | Playwright — docs | https://playwright.dev/docs/intro | Emulação de dispositivos, screenshots, console/rede, traces |
| axe-core | Deque — axe-core | https://github.com/dequelabs/axe-core | Regras automatizadas de acessibilidade e seus limites |
| Core Web Vitals | web.dev | https://web.dev/articles/vitals | LCP, INP, CLS e limites "bons" vigentes |
| PWA | web.dev — PWA | https://web.dev/learn/pwa | Manifest, service worker, instalabilidade |
| OpenAPI | OpenAPI Initiative | https://spec.openapis.org/oas/latest.html | Especificação do contrato de API |

## Não verificado nesta skill

- Versões estáveis atuais de qualquer tecnologia candidata (React, Vite,
  Tailwind, FastAPI, PostgreSQL etc.): **não verificado** aqui de propósito
  — a fase 2 verifica no dia, no registro oficial de cada uma, e registra
  fonte e data no plano.
- Limites numéricos vigentes de Core Web Vitals e regras atuais do
  axe-core: conferir nas fontes acima no momento do uso.
