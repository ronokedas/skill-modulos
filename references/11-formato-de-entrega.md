# 11 — Formato de entrega do pacote de prompts (Fase 5)

Depois do `aprovado`, do `PLANO/` criado e do `validar_plano.py` passando,
entregue nesta ordem — nada além disso neste chat:

1. **Resumo do plano** em poucas linhas: nicho, stack decidida, nº de
   chats, pasta do projeto.
2. **Tabela de execução**:

   | Ordem | Chat | Onda | Pode rodar em paralelo com | Depende de |
   |---|---|---|---|---|
   | 1 | 00 — Fundação | 0 | — (sozinho) | — |
   | 2 | Módulo X | 1 | demais módulos | fundação (tag `fundacao`) |
   | … | … | … | … | … |
   | último | Final — Integrador e QA | 2 | — (sozinho) | todos os módulos |

3. **Como usar** (3–6 passos curtos): rode o 00 sozinho; espere o commit e
   a tag `fundacao`; abra os chats de módulo e cole um prompt em cada; ao
   terminarem todos, rode o final. Se um chat parar, recole o mesmo prompt
   num chat novo (retomada idempotente).
4. **Cada prompt em bloco de código separado**, com título — e também salvo
   em `PLANO/prompts/` no projeto. Não resuma prompt; cole inteiro.
5. **Pontos de atenção**: exposição de rede (sem login), recursos da
   máquina (máx. 4–5 chats simultâneos), suposições assumidas e o que ficou
   `não verificado`.

## Regras da entrega

- Mostre a saída real do `validar_plano.py` (passou, com o hash).
- Não construa o sistema neste chat nem prometa resultado dos outros chats.
- Se o validador reprovar, corrija o plano e revalide; não entregue pacote
  reprovado nem afrouxe o validador para passar.
