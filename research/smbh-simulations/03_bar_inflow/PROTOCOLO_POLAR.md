# D2 — protótipo polar conservativo (protocolo anterior à execução)

Após D1 em 128² identificar torque cartesiano discreto superior ao físico,
testar uma formulação que advecta J=r rho v_phi diretamente. Evolui
(rho, rho v_r, J), P=c_s² rho, com volumes A=0,5(r_+²-r_-²)dphi,
fluxos radiais ponderados por r_face e azimutais por dr; fonte radial
(rho v_phi²+P)/r + rho g_r, fonte J=r rho g_phi.
Fluxos HLL com reconstrução MC em primitivas; SSP-RK2, CFL 0,35.
Conservação de J verificada por balanço independente dos fluxos de face
e torque analítico. Os pisos entram no balanço de massa, não J.
A malha é um anel, não cobre a origem nem os cantos do domínio cartesiano.
Em D2a testar disco kepleriano de densidade constante, GM=1, som 0,08,
r=[0,2;2], paredes radiais refletoras, sem barra/sink, periodicidade phi,
até um período a r=1. Resoluções 48x64 e 96x128. Passa se fechamento
M e J <1e-9, velocidade radial rms/c_s <0,1 e erro relativo rms de
velocidade azimutal <2%; ao refinar, erros não podem aumentar.
Só então executar D2b (barra e controle) no anel r=[0,04;2], outflow
radial, mesmo potencial e sink cartesiano na parte r<0,06 que a malha
resolve, J e massa do inner boundary registrados separadamente.
Janela tardia do módulo D1, ou teste piloto em época mais curta que
deve ser identificado como tal. A área de sink e o domínio diferem do
cartesiano: fechamento não prova convergência da taxa de acreção.

## D2c — hipótese de difusão de cisalhamento estacionário
Registrado após a falha D2a, antes do teste D2c. Com rho_L=rho_R, u_n=0 e velocidades tangenciais distintas, HLL dá fluxo de massa nulo, porém difunde momento tangencial. A variante mantém massa e pressão HLL e substitui apenas fluxo tangencial sub-sônico por F_rho*v_t,upwind. Não é um HLLC geral nem validação de choques. Teste unitário exige F_rho=0 e F_t=0 no estado de cisalhamento e fluxo físico no estado uniforme. Repetir os mesmos gates keplerianos D2a, em ambas as resoluções; em caso de aprovação, executar controle e barra em 64x96 e 96x128 por 0,5 período, janela final 40% (barra ainda em rampa), sem usar como evidência tardia ou de convergência física. Preservar resultado HLL separado.

## D2d — condição de contorno unidirecional
Após D2c, o fluxo líquido pela fronteira interna foi negativo (entrada de
massa no anel), apesar do ghost cell supostamente outflow. Registrar antes
da execução: se o fluxo calculado por HLL entra pelo limite radial do
domínio, substituir pelo fluxo de uma interface refletora com o estado
interior espelhado (zero massa e momento tangencial; pressão mantida).
Nos demais casos manter HLL. Verificar o sinal do fluxo de massa em todas
as faces dos dois limites a cada estágio, fechamento e novamente o teste
Kepler. Repetir os quatro pilotos curtos D2c sem alterar outros parâmetros.
Essa condição de diodo é uma escolha de modelo de fronteira; não prova que
a origem física esteja resolvida. Não alterar o resultado D2c.
