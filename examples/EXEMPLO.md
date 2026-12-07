# EXEMPLO — ilustrativo, não é evidência de execução real

> Entrada e saída abaixo são fictícias e genéricas (`sistema-exemplo`,
> módulos `modulo-a` a `modulo-d`), só para mostrar o formato. Nenhum
> sistema foi construído neste exemplo e nada aqui é requisito para um
> sistema real: cada uso começa do briefing atual.

## Entrada (o que o usuário cola)

Do `PROMPT-ATIVACAO.txt`, preenchido:

```text
SISTEMA DESEJADO: Painel genérico de exemplo, com cadastro de itens,
processamento de registros, acompanhamento de movimentações e relatório
mensal. Uso no PC principal e no celular na rede local.
PASTA DE DESTINO: C:\Sistemas\sistema-exemplo
```

## Saída ilustrativa da fase 3 (resumo do plano)

- **Stack decidida (ADR resumido):** SPA React+TypeScript+Vite; backend
  TypeScript leve + Zod; PostgreSQL; container web com proxy `/api`
  (mesma origem). Versões: verificadas no dia da execução real.
- **Módulos (fatias verticais):** `modulo-a` (cadastros), `modulo-b`
  (processamento), `modulo-c` (movimentações), `modulo-d` (relatórios).
- **Prompts:** 6 no total — 00 fundação, 4 módulos, final integrador/QA.
- **Exposição:** `127.0.0.1` por padrão; celular na rede local via
  `BIND_ADDRESS`, com aviso de risco (sem login).
- **Suposições explícitas:** um único PC principal; sem integração
  externa; sem envio de mensagens na primeira versão.

## Saída ilustrativa da fase 5 (após `aprovado`)

| Ordem | Chat | Onda | Paralelo com | Depende de |
|---|---|---|---|---|
| 1 | 00 — Fundação | 0 | — | — |
| 2 | Módulo modulo-a | 1 | modulo-b, modulo-c, modulo-d | fundação |
| 3 | Módulo modulo-b | 1 | modulo-a, modulo-c, modulo-d | fundação |
| 4 | Módulo modulo-c | 1 | modulo-a, modulo-b, modulo-d | fundação |
| 5 | Módulo modulo-d | 1 | modulo-a, modulo-b, modulo-c | fundação |
| 6 | Final — Integrador e QA | 2 | — | todos os módulos |

Seguido de: como usar em passos curtos, cada prompt inteiro em bloco
separado (também salvos em `PLANO\prompts\`), saída real do
`validar_plano.py` e pontos de atenção.
