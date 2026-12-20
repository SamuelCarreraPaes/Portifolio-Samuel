# Tarefa A — previsão registrada antes da simulação

No limite idealizado de balanço de momento a uma dispersão fixa, a força
efetiva é f_c L_Edd/c, proporcional a f_c M_BH. Se a força necessária
para expulsar gás é independente da geometria, segue M_sigma ∝ 1/f_c.
Logo, a normalização deve crescer em geometrias de menor acoplamento,
com deslocamento previsto Δlog10 M = -log10(f_c/f_c,iso).
Não se espera igualdade exata se o crescimento for limitado pela
alimentação, pelo tempo disponível ou por outros sumidouros de gás.

Protocolo: manter os parâmetros originais e as mesmas populações e sementes;
usar o acoplamento relativo em R<0,3 de cada malha do módulo 04, sem ajuste;
testar iso, jet, precess, sweep, mistura equiprovável e controle sem feedback.
Medir normalização, dispersão, sensibilidade à alimentação, deslocamentos
pareados e contribuição geométrica (variância condicional entre os quatro
contrafactuais por galáxia). Comparar a dispersão total com a referência de
0,29 dex, sem interpretar a mistura uniforme como distribuição observada.
Usar as duas malhas originais e dois passos temporais (200 mil e 100 mil
anos); examinar estabilidade de normalizações e diferenças de geometria.
A referência de acoplamento é energia retida, não momento transferido: a
identificação de ambas é uma hipótese de parametrização, não uma medição
física de acoplamento de momento. O resultado é indicativo (2D planar,
unidades de código).
