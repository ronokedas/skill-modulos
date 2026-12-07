# 01 — Entrevista (Fase 1, Estado A)

Objetivo: briefing confirmado sem cansar o usuário. Máximo de **2 rodadas**.
Cada pergunta traz **padrão sugerido**; o usuário pode responder "padrão"
para tudo que concordar. Ofereça o **modo rápido**: ele escreve um parágrafo
e você devolve uma tabela de suposições para confirmar/corrigir.

## Cobertura mínima

Agrupe em rodadas temáticas; não despeje 30 perguntas soltas.

**Rodada 1 — o sistema**
- Nicho e público (quem usa, quantas pessoas, nível técnico).
- Problema que o painel resolve; o que hoje é feito na mão/planilha.
- Funções principais (sem as quais não serve) e secundárias (desejáveis).
- Entidades e relacionamentos (ex.: cliente → pedidos → itens), em
  linguagem do nicho, não de banco.
- Fluxos críticos (o caminho que não pode quebrar; ex.: cadastrar →
  cadastrar → processar → relatar).
- Fontes e volume de dados; integração externa (API, importação CSV,
  planilha) e se há dado inicial para importar.

**Rodada 2 — operação e visual**
- Relatórios, exportações (CSV/PDF) e gráficos esperados.
- Tempo real e notificações (precisa atualizar sozinho? avisar quem, como?).
- Uploads (fotos, documentos; tamanho e tipo).
- Idioma, fuso e formatos (padrão: pt-BR, fuso local, datas exibidas
  locais e gravadas em UTC).
- Referências visuais que gosta e que detesta; tema claro, escuro ou ambos
  (padrão: ambos, seguindo o sistema, com alternância manual).
- **Onde vai rodar: somente este PC, rede local ou acesso externo.**
  Padrão: somente este PC (`127.0.0.1`).
- Portas disponíveis/conhecidas em uso; pasta de destino.
- Quantos chats pretende rodar ao mesmo tempo (padrão: até 4–5).
- Restrições: tecnologias obrigatórias ou proibidas; prazo; orçamento de
  serviços externos (padrão: nenhum serviço pago).

## Regras

- Nunca assuma em silêncio: o que não for respondido vira **suposição
  explícita** no plano, listada numa tabela "Suposições".
- Se ele quiser acesso fora do PC: registre o risco no plano e recomende
  proteção na camada de rede **fora do app** (VPN ou proteção do túnel).
  Não implemente login; não toque em VPS/Caddy existente.
- Pergunte só o que muda decisão. Detalhe que a pesquisa do nicho resolve
  (referência 02) não vira pergunta.
- Ao fim, devolva o briefing em tópicos curtos e peça confirmação antes da
  fase 2. Correção aqui é barata; depois do contrato congelado, não é.

## Saída da fase

Briefing confirmado: nicho, público, funções priorizadas, entidades,
fluxos críticos, dados/integrações, relatórios, tempo real, uploads,
idioma/fuso, direção visual inicial, exposição de rede, pasta, nº de chats,
restrições e tabela de suposições.
