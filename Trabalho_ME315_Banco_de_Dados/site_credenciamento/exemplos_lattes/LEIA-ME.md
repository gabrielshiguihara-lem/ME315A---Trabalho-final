# Currículos Lattes fictícios para teste

Os 7 arquivos desta pasta são **currículos inventados**, que não correspondem a nenhuma
pessoa real. Eles seguem o mesmo formato do XML exportado pelo Lattes e usam
revistas e ISSNs reais do SJR, para que o cruzamento funcione.

Envie cada um na tela "Enviar o Lattes", deixe 2026 como ano da solicitação e
clique em "Calcular pontuação". Os resultados abaixo foram conferidos no site
com os 10 anos de SJR (2016 a 2025).

| Arquivo | O que testa | Período | Pontuação | Situação |
|---|---|---|---|---|
| `01_ana_folgado.xml` | Caso simples, sem licenças. Tem 5 artigos bons, então um fica "fora dos 4 melhores" | 2022–2025 | **3,969** | Atinge |
| `02_bruno_abaixo_do_minimo.xml` | Revistas fracas: 2 artigos com pᵢ < 0,25 e 1 fora do SJR | 2022–2025 | **0,776** | Não atinge (faltam 0,474) |
| `03_carla_licenca_maternidade.xml` | Licença-maternidade em 2023 (+2 anos) | 2020–2025 | **2,257** | Atinge (sem a licença: 0,366) |
| `04_daniel_licenca_medica.xml` | Licença médica de 435 dias em 2022–2023 (+2 anos). Uma 2ª licença médica, de 2019, fica fora do período e não conta | 2020–2025 | **2,572** | Atinge (sem a licença: 0,669) |
| `05_eduarda_pcd.xml` | Docente PcD (campo `PCD="SIM"` no XML, já vem marcado na tela) (+2 anos) | 2020–2025 | **2,180** | Atinge (sem PcD: 0,411) |
| `06_fabio_revistas_fora_do_sjr.xml` | 4 artigos fora do SJR (um deles sem ISSN) e 1 artigo de 2026, que fica fora do período | 2022–2025 | **0,395** | Não atinge |
| `07_gabriela_combinado.xml` | Maternidade + PcD (não se acumulam: +2) + licença médica de 180 dias (+1). O artigo de 2018 fica de fora | 2019–2025 | **2,296** | Atinge (sem nada: 0,366) |

## Testes que valem a pena fazer na tela "Situações especiais"

- **Carla ou Daniel:** clique em "Remover" na licença e recalcule. O período volta
  para 2022–2025 e a pontuação cai para o valor entre parênteses na tabela.
- **Gabriela:** remova as duas licenças e desmarque PcD para chegar a 2022–2025 (0,366).
- **Eduarda:** desmarque a opção PcD e recalcule. Ela passa a não atingir o mínimo.
- **Bruno:** adicione uma licença de parentalidade em 2023. O período vira 2020–2025, mas
  ele não tem artigos em 2020–2021. A pontuação sobe só um pouco, para 0,843, porque as
  revistas dele tiveram percentis melhores em 2020–2021. Ele continua sem atingir o mínimo.

O mesmo artigo pode ter pᵢ diferente de um caso para outro. Isso é esperado: o pᵢ é o maior
percentil da revista **nos anos do período**, então um período mais longo pode incluir um ano
melhor para a revista. Por exemplo, o Sankhya A vale 0,366 em 2020–2025 e 0,403 em 2019–2025.
