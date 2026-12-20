# D5 — transporte angular explícito e duração
Base f56439bc5fe3ef1f2024b67770b2f31d6bfe6b0c. Antes dos testes:
D4 não demonstrou convergência nem excesso positivo de captura.
Hipótese: transporte radial de momento angular adicional pode
reduzir o armazenamento, mas não implica que a barra aumente a
captura relativa ao controle. Discriminar aumento geral de captura
por viscosidade de uma interação específica barra×viscosidade.

## Modelo
Closure experimental de tensão de cisalhamento radial r-phi
(isotérmico; NÃO tensor Navier–Stokes completo, MHD ou SG).
Fluxo conservativo de J por face F_v=-r_f^3 nu_f Sigma_f dOmega/dr,
Omega=J/(Sigma*r^2), média harmônica de Sigma, nu_f=alpha*c_s²/ Omega_circ,
Omega_circ=1/sqrt(r²+.05²) do potencial axisimétrico original.
Sem torque viscoso nas duas fronteiras físicas. Sem fontes
viscosas artificiais de massa; aquecimento dissipado implicitamente
pela hipótese isotérmica. Não atribuir alpha a observação nem
equivaler a tensões magnéticas. Fontes:
Lynden-Bell & Pringle 1974, https://doi.org/10.1093/mnras/168.3.603 ;
https://wwwmpa.mpa-garching.mpg.de/~henk/pub/imprsaccretion.pdf ;
Kim & Stone 2012, https://arxiv.org/abs/1204.0073 (motivação
qualitativa de transporte adicional; não reproduzimos MHD).

## D5a: validação isolada ANTES da exploração
Testes de fluxo zero para rot. sólida, sinal de fluxo para
cisalhamento, conservação global e dissipação não negativa.
Difusão pura de Omega com Sigma constante, domínio com
zero gradiente de Omega nas faces: Omega=J1(k*r)/r*exp(-nu*k²*t),
onde k=segundo zero de J2, rmin=primeiro/segundo zero de J2,
rmax=1, nu=.01, t=1. Comparar Omega nos centros (erro L1
normalizado pela média abs exata), 32/64/128, ordem 64->128
>1.7 e erro fino <1e-3. SSP-RK2 passo conservativo tal que
dt*diagonal_bound<=.4; verificar ausência de aumento de energia
rotacional e conservação J <1e-11; repetir fino com fator .2.
Conservar D4 para alpha=0, teste bitwise em estados positivos,
comparando os primeiros oito componentes de budget e estado
final com P.evolve. P.evolve original não será alterado.

## D5b: exploração pareada e duração
Mesmas malhas alinhadas D4, geometria, potencial, diodo, sink,
c_s, dt clipping 0.1 período; alpha=0,0.1,1 (1 é cenário
extremo de transporte, não valor derivado ou calibrado).
Em r=.17, t_visc~r²/nu ~3.4/alpha períodos; antecipar
que alpha=.1 pode requerer tempos mais longos.
98x64: todos os 6 cenários (barra/controle em cada alpha) até
5 períodos; métricas nas janelas 1.5–2.5 e 4–5.
196x128: par alpha=1 até 2.5, escolhidos antes dos resultados,
estender a 5 somente se orçamento permitir. Comparar alpha=0
fino de D4 em 1.5–2.5. Nenhuma terceira malha nesta sessão.
D5b é exploração de modelo, não calibração de alpha.
Tempo máximo por cenário 240s, checkpoint local e
registro de janela parcial se incompleto. Nenhuma comparação de
janela incompleta como se completa. Registrar massa, J, fluxo advectivo
(na verdade fluxo numérico hidrodinâmico), fluxo viscoso,
torque externo, sink e fluxo interno separados, floor.
Gates numéricos: fechamento relativo M/J <1e-9,
floor regional / M inicial <1e-5, sem ingresso pela fronteira,
dissipação >=0, estados finitos. Separar floor gate do balanço.
Gates científicos: excessos barra-controle para massa removida
(sink, e sink+saída interna), fluxo para r=.30, acumulação e
torque externo; interação barra×alpha = excesso(alpha)-excesso(0)
mesma janela. Para promover aumento de captura: excedente de
sink e remoção total >0, torque negativo, influxo positivo,
consistência de sinais e diferença relativa <10% (normalizada
pela magnitude fina) em duas malhas. Checar duração e dependência
do alpha; nenhum alpha escolhido retrospectivamente para
confirmar hipótese. Se sinal falhar ou convergência não
demonstrada, não promover. Não confundir fluxo viscoso com
torque externo nem transporte em .30 com acreção física.
