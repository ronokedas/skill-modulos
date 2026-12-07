# 07 — Padrão frontend e mobile

Desktop primeiro, compatibilidade máxima mobile: layout mobile **real**,
não "desktop espremido".

## Matriz de verificação

- Viewports: 360×800, 390×844, 412×915, 768×1024, 1024×768, 1280×800,
  1440×900, 1920×1080.
- Motores: Chromium, WebKit (proxy do Safari iOS) e Firefox.

## Regras de layout e interação

- Navegação inferior ou gaveta no mobile; tabelas viram cartões ou rolagem
  horizontal contida com coluna fixa; gráficos responsivos com tooltip por
  toque.
- Inputs com `font-size ≥ 16px` (evita zoom automático do iOS); alvos de
  toque ≥ 44 px; `dvh` e safe-area respeitados.
- Nenhuma interação depende só de `hover`; tudo funciona por toque e por
  teclado.
- **PWA instalável**: manifest, ícones, service worker de shell.
- Tema claro e escuro por `prefers-color-scheme` com alternância manual;
  respeito a `prefers-reduced-motion`.
- Fontes **auto-hospedadas** (sem CDN; funciona offline na rede local),
  licença aberta.

## Estados obrigatórios

Todo componente de dados tem: **carregando** (skeleton), **vazio** (com
ação), **erro** (com retry), **parcial** e **populado**. Formulários com
validação inline, estado de envio e desfazer quando fizer sentido.

## Desempenho e acessibilidade

- Orçamentos: LCP, INP e CLS dentro dos limites atuais "bons" do Core Web
  Vitals, conferidos com throttling; JS inicial pequeno por rota (code
  splitting). Verifique os limites atuais no dia (referência FONTES).
- WCAG 2.2 AA: foco visível, ordem de tabulação lógica, rótulos,
  contraste calculado, landmarks, navegação por teclado completa.
  Automação (axe-core) cobre só parte do WCAG — teclado e leitor de tela
  exigem checagem manual descrita no relatório final.
- Cliente da API gerado do OpenAPI; dados via camada de cache/consulta
  (ex.: TanStack Query), sem fetch solto espalhado.
