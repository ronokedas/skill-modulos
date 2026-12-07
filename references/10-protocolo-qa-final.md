# 10 — Protocolo de QA do prompt final

O chat final integra, verifica, corrige, **abre o sistema, verifica
visualmente** e entrega pronto para uso real — com **evidência real em
arquivo** (`RELATORIO/`), nunca só afirmação.

1. **Integração**: merge de um módulo por vez (`--no-ff`, na ordem do
   plano), testes após cada merge; conflito resolve preservando primeiro
   o contrato, depois a intenção da funcionalidade.
2. **Partida do zero**: `docker compose down -v` (só no projeto principal),
   build sem cache, subida, healthchecks verdes, migrações e seeds
   aplicados; reinício dos containers **sem perder dados**.
3. **Backend**: testes unitários e de integração; conformidade com o
   OpenAPI (cada `operationId` implementado e respondendo conforme o
   esquema); casos de erro e limites; índices e N+1 nas rotas principais;
   backup e restauração testados de verdade.
4. **Frontend, para cada rota × viewport × tema** (matriz da referência
   07): screenshot; zero erros de console; zero 4xx/5xx inesperados; sem
   rolagem horizontal indevida; sem elementos sobrepostos/cortados
   (checagem programática de caixas); alvos de toque ≥ 44 px; foco;
   **axe-core** sem violações críticas ou sérias.
5. **E2E dos caminhos críticos** (Playwright) em desktop e mobile,
   incluindo estados de carregamento, vazio e erro forçados com mock de
   rede.
6. **Desempenho**: Lighthouse ou equivalente com throttling nas páginas-
   chave; relate os números reais.
7. **Segurança**: controles da referência 09 testados; varredura de
   dependências/imagem; checagem de que nada sensível foi commitado.
8. **Verificação visual honesta**: se a IA **consegue ver** as imagens,
   descreve defeitos concretos **observados** (alinhamento, hierarquia,
   contraste, consistência com o `DESIGN.md`), corrige e re-verifica. Se
   **não consegue**, não afirma revisão visual: usa as checagens
   programáticas e gera `RELATORIO/galeria.html` (telas × viewports ×
   temas lado a lado) para o usuário revisar, marcando **"revisão visual
   humana pendente"**. Automação de acessibilidade cobre só parte do WCAG;
   teclado e leitor de tela exigem checagem manual descrita no relatório.
9. **Laço de correção**: achou defeito → corrige → roda de novo. Máximo de
   3 ciclos por classe de defeito; depois, pendência com causa provável.
10. **Veredito**: `PRONTO`, `PRONTO COM RESSALVAS` ou `NÃO PRONTO`, com
    lista de bloqueios. `INCONCLUSIVO` quando faltar base de comparação ou
    ferramenta — nunca um "aprovado" silencioso.
11. **Entregáveis**: `LEIA-ME.md` do projeto (iniciar, parar, backup,
    restaurar, acessar pelo celular na rede local, solução de problemas),
    `RELATORIO/RELATORIO_FINAL.md`, scripts, `.env.example` e `.worktrees/`
    limpa ao final (worktrees removidos após o merge; branches preservadas
    até o usuário autorizar a remoção).
