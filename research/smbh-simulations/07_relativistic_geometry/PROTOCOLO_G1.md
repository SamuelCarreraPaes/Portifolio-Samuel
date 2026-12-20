# G1 — benchmarks de fundo fixo na relatividade geral
Pré-registro antes de executar. Independente da hidro Newtoniana
e não uma simulação de Einstein dinâmica, GRMHD ou gravidade
quântica. Unidades geométricas G=c=M=1. Métricas exatas
Schwarzschild e Kerr estacionárias, partículas/luz de teste,
sem reação sobre a métrica. Não inferir mudança de topologia,
cura de singularidade, nem evolução de horizonte a partir de trajetórias.

Referências:
- Tong, General Relativity, seção 6:
  https://www.damtp.cam.ac.uk/user/tong/gr/grhtml/S6.html
- Kunduri, General Relativity lecture notes, Schwarzschild e
  Eddington-Finkelstein:
  https://www.math.mun.ca/~hkkunduri/GR_Lecture_Notes.pdf
- Reall, Black Holes, seção 4.8:
  https://www.damtp.cam.ac.uk/user/hsr1000/black_holes_lectures_2015.pdf
- Bozza 2002, https://arxiv.org/abs/gr-qc/0208075
- Bozza 2003, https://arxiv.org/abs/gr-qc/0210109
- Tsukamoto 2023, https://doi.org/10.1140/epjc/s10052-023-11419-9

## G1a — focalização radial e curvatura
Schwarzschild, congruência nula radial ingoing E=1:
dr/dlambda=-1, theta=-2/r, A/A0=(r/r0)^2. Raychaudhuri
dtheta/dlambda=-theta²/2 (vácuo e congruência radial esfericamente
simétrica sem cisalhamento/twist); integrar r0=10 até r=.02,
e comparar a soluções analíticas. Controle Minkowski: a
convergência radial esférica tem a mesma expansão; não atribuir
a contração geométrica em si à curvatura. Kretschmann
K=48/r^6, finito em r=2, divergente no limite r->0; não integrar
através de singularidade. Gate relativo <1e-5 e convergência
numérica entre tolerâncias 1e-8/1e-11.
Queda radial timelike de repouso no infinito E=1, r0=10:
dr/dtau=-sqrt(2/r), tau(r) analítica; desvios geodésicos
ortonormais radial x e transversal y, x''=2x/r³,
y''=-y/r³, x=y=1, x'=y'=0 inicialmente.
Analíticas x=(r/r0)^2/5+4/5*sqrt(r0/r),
y=2sqrt(r/r0)-r/r0; validar ponto a ponto em r>0.
Controle tensor de maré plano zero para separações iniciais
fixas; não confundir com controle de feixe nulo convergente.
Gate numérico relativo <1e-5 e tempo próprio horizonte
até r->0 =4/3 (extrapolação analítica; nunca integrar r=0).
Mostrar que compressão transversal vem acompanhada de
estiramento radial, não fusão de um volume finito.

## G1b — captura causal e coordenadas regulares
Nulos radiais de saída em Eddington-Finkelstein avançado
dr/dv=(1-2/r)/2, condições r0=1.9,2,2.1, v=0..10
(parar em .05). Invariante sinal e r=2 fixo; cruzamento
ingoing de r=2 é regular. Não identificar horizonte com
singularidade. Tempo próprio de observador estático fora
do horizonte sqrt(1-2/r)*dt; estático não existe no horizonte.

## G1c — geodésicas nulas equatoriais no campo forte
Kerr a=0,.5,.9 (subextremos). E=1,Q=0,
R(r)=(r²+a²-ab)^2-Delta(b-a)^2, Delta=r²-2r+a².
R/r=r³+(a²-b²)r+2(b-a)^2. r_plus=1+sqrt(1-a²).
Críticos equatoriais r_ph=2[1+cos((2/3)acos(-s*a))],
bcrit=a+s*r_ph^(3/2), s=+/-1. Testar zero duplo de R e R'
e classificar captura/dispersão via maior raiz externa
para b=bcrit*(1±eps), eps=1e-2..1e-6. Validar Schwarzschild
com bcrit=±3sqrt(3) e rph=3, controle a=0,M=0 flat
desvio zero. Ângulo dispersão via quadratura regularizada
r=r_turn/x, x=1-s². Para a=0 regressão linear da deflexão
vs -ln(eps) (eps<=1e-3): inclinação 1±.03 (limite de Bozza).
Para capturados, integrar azimute regular ingoing Kerr
até r_plus (partida r=50), não Boyer-Lindquist singular:
dphi_tilde/dr (módulo)=
[(b-a)+a(b-a)^2/(P+sqrt(R))]/sqrt(R), P=r²+a²-ab.
Ângulos coordenados não são observáveis invariantes de
entrelace. Frame-dragging equatorial ZAMO omega=2a/
(r³+a²r+2a²), tende a Omega_H=a/(2r_plus) por fora.
ZAMO não é observador estático no horizonte.
Keplerian hydro não será extrapolada a essas escalas.
