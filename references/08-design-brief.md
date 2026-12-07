# 08 — Design brief (anti-genérico)

A skill produz um **Design Brief específico do nicho**; o `DESIGN.md` na
raiz do projeto (de `templates/DESIGN.md.tpl`) é a **fonte única do design**
para todos os chats. Tokens em `PLANO/contrato/design-tokens.json`,
consumidos pelo Tailwind e pelo CSS. Módulo não inventa cor/fonte/espaço:
usa tokens e componentes da fundação.

## Conteúdo do brief

- Público, emoção desejada, densidade de informação, referências reais do
  nicho e anti-referências (o que evitar, com exemplo).
- **Processo anti-genérico**: gere 5 direções de arte, da mais provável
  (genérica) à menos provável (distintiva); descarte as 1–2 mais genéricas
  e justifique a escolhida. Nada de visual padrão: evite as fontes e
  paletas de "template de IA"; escolha com intenção ligada ao nicho.
- **Tipografia**: fonte de display com personalidade, fonte de texto
  sóbria, monoespaçada ou numérica com `tabular-nums` para dados. Escala
  modular. Fontes auto-hospedadas, licença aberta.
- **Cor em OKLCH**: neutros levemente tingidos, **razões de contraste
  calculadas** (não "parece ok"), paleta de gráficos amigável a daltonismo,
  tema claro e escuro derivados dos mesmos tokens.
- Espaçamento, raios, elevação, bordas; movimento (durações, curvas, regra
  de redução); iconografia consistente; ilustrações próprias quando houver
  (sem banco de imagens genérico); microcopy no tom da marca, em pt-BR.
- Catálogo de estados (carregando/vazio/erro/parcial/populado) e de
  componentes da fundação, com a regra de composição entre eles.

## Regras para os chats de módulo

- Usar só tokens e componentes listados; componente novo de uso único pode
  nascer no módulo, seguindo os tokens; uso compartilhado é pedido de
  mudança para a fundação/final.
- Densidade e hierarquia conforme o brief: tela de trabalho diário não é
  página de marketing.
- Verificação visual no prompt final compara as telas com este brief
  (referência 10) — desvio de token é defeito, não gosto pessoal.

## Entrega do brief no plano

O plano mestre apresenta: direção escolhida e descartadas, fontes, paleta
com contrastes calculados, densidade e uma descrição de tela-chave do
nicho (a mais usada) em palavras — para o usuário aprovar o rumo visual
junto com o plano, antes de qualquer código.
