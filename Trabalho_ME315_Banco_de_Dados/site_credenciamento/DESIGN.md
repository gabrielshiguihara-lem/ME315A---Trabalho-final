# DESIGN.md — Credenciamento Docente

Direção: **papel acadêmico**. O site deve parecer um documento institucional
bem diagramado (como um parecer ou um artigo), não um app de startup.
Fundo claro levemente quente, texto em tinta escura, títulos com serifa,
tabelas no estilo "booktabs" (só linhas horizontais) e uma única cor de ação.
Sem gradientes, sombras, ícones decorativos ou emojis.

> Esta direção foi definida a partir das regras gerais de design e do pedido
> ("minimalista, acadêmico e sério"); não foi comparada com sites reais.

As fontes são do próprio sistema, para funcionar sem internet.

## Cores (variáveis em `static/estilo.css`)

| Token | Valor | Papel |
|---|---|---|
| `--papel` | `#F7F5F0` | fundo da página |
| `--folha` | `#FFFFFF` | fundo de painéis, tabelas e formulários |
| `--tinta` | `#1D2127` | texto principal (contraste 15:1 sobre `--papel`) |
| `--tinta-suave` | `#565C66` | legendas, notas, rótulos (6,3:1) |
| `--linha` | `#D9D4C9` | bordas e réguas de tabela |
| `--linha-forte` | `#1D2127` | réguas de topo/base das tabelas |
| `--primaria` | `#1F3A5F` | botões, links, foco (azul-tinteiro, 10,8:1) |
| `--primaria-escura` | `#152A45` | hover dos botões |
| `--destaque-fundo` | `#EEF2F7` | linhas escolhidas (os 4 melhores) |
| `--sucesso` | `#22593A` | "Credenciado" |
| `--alerta` | `#7A4B00` | avisos (anos faltando no SJR) |
| `--erro` | `#8E1B1B` | "Não atinge", erros de login/envio |

## Tipografia

- Títulos: serifa do sistema — `"Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif`
- Texto: `-apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`
- Números em tabelas: `font-variant-numeric: tabular-nums`, alinhados à direita

| Uso | Tamanho / altura de linha | Peso |
|---|---|---|
| Título da página (h1) | 32 / 40 | 500, serifa |
| Seção (h2) | 22 / 30 | 500, serifa |
| Subseção (h3) | 17 / 24 | 600 |
| Texto | 16 / 26 | 400 |
| Tabela | 15 / 22 | 400 |
| Rótulos e notas | 13 / 20 | 500 (rótulos em versalete leve) |
| Número de destaque (pontuação) | 48 / 52 | 400, serifa |

Linha de texto corrido: no máximo 70 caracteres.

## Espaçamento

Escala de 4: `4, 8, 12, 16, 24, 32, 48, 64`. Largura do conteúdo: 1040 px,
com 24 px de margem lateral (16 px no celular). Entre seções: 48 px.

## Forma

Raio de 2 px em botões e campos; 0 nas tabelas. Bordas de 1 px. Sem sombras.

## Componentes

- **Cabeçalho**: nome do site em serifa à esquerda; navegação em texto à direita;
  item ativo sublinhado em `--primaria`. Régua fina embaixo.
- **Botões**: primário (fundo `--primaria`, texto branco); secundário (borda
  `--primaria`, texto `--primaria`); discreto (só texto sublinhado).
  Foco: anel de 2 px `--primaria` com 2 px de afastamento. Desabilitado: 40% de opacidade.
- **Campos**: fundo `--folha`, borda `--linha`, foco com borda `--primaria`.
  Rótulo sempre acima do campo.
- **Tabelas**: régua grossa no topo e na base, régua fina sob o cabeçalho,
  sem linhas verticais; cabeçalho em rótulo pequeno; números à direita.
- **Veredito**: bloco com a soma em número grande, o mínimo exigido ao lado e
  a situação em texto colorido ("Credenciado" / "Não atinge o mínimo").
- **Avisos**: faixa com borda à esquerda de 3 px na cor do aviso.
- **Rodapé**: uma linha de texto suave com a fonte dos dados.

## Imagens e ícones

Nenhum. A hierarquia vem só da tipografia, do espaço e das réguas.

## Impressão

O relatório usa `@media print`: some a navegação e os botões, fundo branco,
fonte serifada em 11 pt.
