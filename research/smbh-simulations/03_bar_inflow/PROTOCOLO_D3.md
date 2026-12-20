# D3 — validação independente do protótipo polar
Registro anterior aos testes D3 (base 08650c55). Não ajustar limites
após observar resultados. D2 verificou equilíbrio constante e pilotos
curtos, não ondas, choques nem estabilidade com densidade radial variável.

## D3a: fluxo e reconstrução 1D
Implementar harness separado usando as MESMAS funções HLL/MC do protótipo,
SSP-RK2, domínio periódico [0,2pi]. Estado conservado (rho,rho*u,rho*v_t).
Comparar contato advectado liso (rho=1,u=+/-0,4,c=1,v_t=0,3*sin x)
e descontínuo (+0,3/-0,3 em meia-volta), até t=2, com solução de
translação exata. Malhas 64,128,256. Rodar HLL e variante de contato;
o gate é da variante. Conferir uniformidade de rho,u e conservação de
todos os três componentes <1e-10, positividade em todos os estágios
sem piso, CFL=.35. Erro L1 de v_t normalizado por 0,3: no fino <0,03
para liso e <0,10 para descontínuo, decresce monotonamente; ordem
entre 128/256 >1,3 no liso; limites sem overshoot para descontínuo.

## D3b: fluxo azimutal real em anel restrito
Usar P.rhs original em um único anel r=1, paredes radiais refletoras,
projetar explicitamente d(rho v_r)/dt=0, i.e. força de restrição
externa radial. O subsistema rho e J é exatamente Euler isotérmico
1D periódico em x=r*phi. Sem sink, sem barra, sem pisos. Isso valida
o fluxo azimutal da implementação polar, NÃO uma onda radial livre.
Solução lisa não linear: u=A*sin(x0), rho=exp(u/c), A=0,05,c=1,
x=x0+(u+c)t antes de cruzamento de características, t=1,2.
Solução exata por Newton e média de célula com quadratura. Malhas
64/128/256. Erro L1 rho normalizado por A/c e erro L1 u por A,
ambos <0,03 no fino e ordem 128/256 >1,3.
Choque isotérmico: problema periódico com duas interfaces opostas
distantes pi; usar solução exata de Riemann antes de interação.
Casos (rhoL,uL;rhoR,uR;t): (1,0;0,125,0;0,35),
(1,0;0,001,0;0,18), (1,2;1,-2;0,35),
(1,-1;1,1;0,35). Solução de estrela por raiz positiva da soma
das curvas de ondas; verificar Rankine-Hugoniot nos choques,
invariantes nas rarefações e ausência de interação.
Erro L1 rho normalizado pela média inicial e u por c: para caso
moderado no fino <0,04; casos severos <0,10, redução do erro entre
64 e 256 em todos os casos. Conservação <1e-10 de massa e J;
positividade em TODOS os estágios sem piso. Repetir 256 a CFL=.2
nos casos severos e moderado; gate sensibilidade: diferença L1
rho e u normalizadas <0,03. Referência metodológica para curvas
isotérmicas: https://cu-numpde.github.io/fall23/slides/2023-12-06-systems.html .
Não usar equações adiabáticas de Sod como solução desta EoS.

## D3c: disco estratificado Kepler completo 2D
P.evolve sem modificação, modo Kepler, paredes refletoras, r=.2..2,
c=.08, rho=r^-1, v_phi=sqrt(1/r-c^2), v_r=0. Equilíbrio analítico
contínuo, não exatamente balanceado pela discretização. Após um
período a r=1, 48x64 e 96x128; Mach radial RMS <0,1, v_phi RMS
relativo <0,02, erro RMS relativo rho <0,05, todos não crescem
com refinamento salvo tolerância 1e-12; conservação <1e-9,
nenhuma massa adicionada pelo piso. Repetir fino com CFL=.2.
Sensibilidade: mudança RMS entre os dois estados finos em rho
relativa <0,02, u_r/c <0,05, v_phi relativa <0,02.
Ao falhar: registrar, identificar causa, testar patch separado,
não apagar benchmark reprovado. D4 somente se gates D3 passarem
ou se uma limitação específica for explicitamente resolvida em
nova versão, com regressão. D4 tem gates próprios de convergência,
não é prova de validade astrofísica.
