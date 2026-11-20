# Rota Segura — identidade visual definitiva

**Versão oficial:** Variação A · Feixe Cirúrgico, aprovada em 14/11/2026. O símbolo usa o contorno de pin e a máscara geométrica fornecidos para esta revisão, em `viewBox="0 0 256 256"`. O círculo de raio 16,5 unidades encontra o canal diagonal que rompe a borda superior direita. O recorte é espaço negativo real por `<mask>`.

## Arquivos

| Uso | Fundo | Símbolo | Horizontal | Empilhada |
|---|---|---|---|---|
| Produto, modo noturno | `#101418` | `svg/rota-segura-symbol-dark.svg` | `svg/rota-segura-horizontal-dark.svg` | `svg/rota-segura-stacked-dark.svg` |
| Documentos, modo claro | `#FFFFFF` | `svg/rota-segura-symbol-light.svg` | `svg/rota-segura-horizontal-light.svg` | `svg/rota-segura-stacked-light.svg` |

Os seis SVGs têm fundo transparente. Aplique cada versão sobre o fundo indicado. O feixe revela a cor desse fundo. Ao inserir mais de uma variante como SVG inline no mesmo documento, mantenha IDs de máscara exclusivos para evitar colisões de referência. Arquivos usados como `<img>` permanecem isolados.

## Cores e contraste

| Elemento | Noturno | Claro |
|---|---|---|
| Fundo | `#101418` | `#FFFFFF` |
| Símbolo e `SEGURA` | `#8FD3B6` | `#2F6F62` |
| `ROTA` | `#F2F5F4` | `#101418` |

Contraste calculado: **10,71:1** para menta sobre grafite e **5,88:1** para verde-petróleo sobre branco. `ROTA` sobre grafite tem **16,86:1**. Esses pares excedem 3:1 para a marca gráfica. O resultado não certifica a acessibilidade de telas, mapas ou estados de interação. O âmbar do sistema (`#D9A441`) permanece reservado a avisos contextuais acompanhados de texto. Vermelho permanece associado a ações críticas, fora da assinatura.

## Tipografia e proporções

A assinatura usa **Plus Jakarta Sans**, caixa alta, com tracking de **0,08 em** e entrelinha **1**. `ROTA` está em peso **500** e cor neutra. `SEGURA` está em peso **700** e cor de acento. As letras dos SVGs foram convertidas em curvas e dispensam a instalação da fonte. A fonte e sua licença OFL acompanham a apresentação em `assets/`.

No lockup horizontal, a altura nominal do símbolo é **1x**. O espaço visual entre o contorno do pin e a primeira letra é de aproximadamente **0,24x**. O wordmark fica centralizado verticalmente, com tamanho tipográfico de **0,5x**. Reserve área livre **externa de 0,5x** em torno do contorno visível da marca. Em 256 unidades nominais, isso equivale a **128 unidades**. Essa área não corresponde ao gap interno do lockup.

O símbolo foi renderizado nos tamanhos de 48, 24 e 16 px. **16 px** é o mínimo proposto para o símbolo isolado. A origem circular mede 33 unidades no arquivo mestre, equivalentes a 2,06 px na redução direta de 256 para 16 px. Essa equivalência geométrica não substitui conferência no navegador e no dispositivo de destino. Use o favicon com base grafite em abas de qualquer tema.

## Aplicação

- Use as assinaturas vetoriais sem girar, esticar, adicionar brilho, gradientes ou efeitos de alarme.
- Preserve a abertura do feixe e a máscara ao editar ou incorporar o SVG.
- Use `web/favicon.svg`, `web/favicon.ico`, os PNGs e `web/site.webmanifest` para web e aplicativo. Ajuste os caminhos em `web/head-snippet.html` ao projeto que receber os arquivos.
- A prancha `prancha-final.html` contém seis slides. As três cenas do último slide são ilustrações do protótipo e não comprovam dados urbanos ou recursos operacionais.
- Use “Condições do trajeto” e estados qualitativos fundamentados. O nome da marca não representa garantia de segurança em uma rota.

A versão definitiva do desenho ainda pode passar por busca de anterioridade e validação de leitura com o público-alvo antes de registro ou lançamento público.
