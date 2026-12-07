# 09 — Segurança de painel sem login

Premissa dura: **sem login, qualquer um que alcance a porta controla o
sistema.** A skill não cria login; compensa com rede e com o app bem
fechado. Se o usuário quiser acesso externo, registre o risco e recomende
proteção na camada de rede fora do app (VPN/proteção do túnel), sem tocar
em VPS, Caddy existente, firewall ou gateway.

## Controles obrigatórios

- **Bind em `127.0.0.1` por padrão**; rede local só via `BIND_ADDRESS`
  explícito, com aviso no `LEIA-ME` do projeto.
- **Allowlist de `Host` e `Origin`** (defesa contra DNS rebinding e contra
  sites maliciosos chamando o serviço local pelo navegador do usuário).
- **CORS fechado**: mesma origem (proxy `/api` no container web); nenhuma
  origem externa liberada sem justificativa no plano.
- Cabeçalhos: CSP restritiva, `X-Content-Type-Options: nosniff`,
  `Referrer-Policy`, `frame-ancestors 'none'` (ou `X-Frame-Options: DENY`).
- Limite de taxa e de tamanho de corpo; timeouts; paginação obrigatória
  (anti-abuso de listagem).
- Validação de entrada e saída em toda borda; consultas parametrizadas
  (sem SQL montado por concatenação); escape de saída no frontend.
- Uploads: tipo e tamanho validados no servidor, nome aleatório, fora da
  raiz web, servidos por rota controlada com content-type seguro.
- SSRF: se o sistema buscar URLs, allowlist de destinos e bloqueio de
  endereços internos/metadados.
- Nenhum endpoint executa comandos, lê caminho arbitrário ou expõe
  variáveis de ambiente/segredos.
- Segredos só em `.env` fora do Git; `.env.example` sem valor real.
- Varredura de dependências (`npm audit`/`pip-audit` ou equivalente) e de
  imagem se houver ferramenta; resultado no relatório final.
- Modo somente leitura (`READ_ONLY=true`) e trilha de auditoria das
  mutações (referência 06).
- Containers: não-root, `no-new-privileges`, `cap_drop: [ALL]` onde viável
  (referência 05).

## Verificação (prompt final)

Testar de verdade: acesso por `Host` não permitido é recusado; requisição
cross-origin sem `Origin` válido é recusada; corpo acima do limite é
recusado; upload de tipo proibido é recusado; nada sensível commitado
(busca por padrões de segredo no histórico entregue).
