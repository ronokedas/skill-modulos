# DESIGN.md — [NOME DO SISTEMA]

Fonte única do design. Todos os chats seguem este arquivo e os tokens em
`PLANO/contrato/design-tokens.json`. Módulo não inventa cor, fonte ou
espaçamento fora daqui; divergência é pedido de mudança.

## Direção

- Nicho e público: [...]
- Emoção desejada: [...]
- Densidade de informação: [baixa/média/alta, com justificativa]
- Referências do nicho: [...]
- Anti-referências (evitar): [...]
- Direções consideradas e descartadas: [5 direções; 1–2 genéricas fora; motivo]
- Direção escolhida e por quê: [...]

## Tipografia

- Display: [fonte, licença, auto-hospedada em ...]
- Texto: [fonte, licença]
- Números/dados: [fonte ou tabular-nums]
- Escala modular: [tamanhos e alturas de linha]

## Cor (OKLCH)

| Token | Claro | Escuro | Uso | Contraste calculado |
|---|---|---|---|---|
| --bg | [...] | [...] | fundo | — |
| --surface | [...] | [...] | cartões | [...] |
| --text | [...] | [...] | texto principal | [razão sobre --bg] |
| --accent | [...] | [...] | ação principal | [razão] |
| --danger / --success / --warning | [...] | [...] | estados | [razões] |

Paleta de gráficos amigável a daltonismo: [cores e ordem de uso].

## Forma e movimento

- Espaçamento (escala): [...] · Raios: [...] · Elevação/bordas: [...]
- Movimento: durações [...], curvas [...], regra `prefers-reduced-motion`: [...]
- Iconografia: [conjunto/estilo, tamanhos] · Ilustrações: [regra ou nenhuma]

## Componentes da fundação

| Componente | Uso | Regra de composição |
|---|---|---|
| [Botão] | [...] | [...] |
| [Tabela/Cartão de dados] | [...] | [...] |
| [Formulário] | [...] | [...] |

Estados obrigatórios de todo componente de dados: carregando (skeleton),
vazio (com ação), erro (com retry), parcial, populado.

## Microcopy

Tom de voz: [...]. Exemplos: vazio "[...]", erro "[...]", sucesso "[...]".
Idioma pt-BR; datas e números no formato local; sem jargão técnico para o
usuário final.
