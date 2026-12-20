# E1 — hidrodinâmica axissimétrica r-z antes de feedback
Base f56439bc. E é independente da falha de acreção D4. Handoff:
validar Sedov esférico, depois iso x jato fixo. Em r-z o volume
real é 2*pi*r dr dz; simular hemisfério z>=0 com reflexão no
equador e eixo. Sem precessão; sem rotação, MHD ou autogravidade.
Conservar massa, momento r,z e energia total incluindo potencial
estático. Fluxos HLL, MC, SSP-RK2, CFL .3, rejeitar estados
não físicos sem piso; fonte geométrica radial p*dr/A cancela
pressão uniforme (A=.5(r_+²-r_-²)). Gravidade por rho*g; fluxos
de energia E_gas+p e Phi_face*fluxo de massa. Fluxos externos
registrados para massa e energia. E1 não injeta fontes de feedback.

Gates:
1. Estado uniforme estático, gravidade desligada: norma max RHS
   <1e-12, sem massa/energia através das faces.
2. Sedov 3D em r,z=[0,1.4], reflexão, gamma=5/3, rho=1, p=1e-5,
   E_explosão_esfera=1 (metade injetada no hemisfério), raio de
   deposição .0525 fixo, energia normalizada usando volumes reais.
   Malhas 80x80 e 160x160, amostras t=.05,.08,.12,.18,.25,.35.
   Medir raio de choque por interpolação bilinear da densidade
   em 17 raios de 5 a 85 graus, cruzamento externo rho=1.2,
   mediana angular. R=1.15*t^(.4) (referência: Rosswog 2020
   https://academic.oup.com/mnras/article/498/3/4230/5897370 ; NASA
   https://ntrs.nasa.gov/api/citations/20130011523/downloads/20130011523.pdf).
   Ajustar log R x log t, expoente dentro .4±.035, erro máximo
   radius <8%, dispersão angular RMS/mediana <5% em cada época;
   erro RMS de raio não aumenta no refinamento.
   M e energia fecham <1e-9 relativo (inclui fluxos).
   Positividade de ambos estágios, zero pisos.
3. Atmosfera esférica estática, potencial logarítmico
   Phi=.5 log(r²+z²+.1²), rho=(1+s²/.1²)^-1, p=.5*rho.
   r,z=[0,1], n=80/160, fronteira externa diodo,
   t=.4 e 1.2. Mach RMS ponderado pela massa <.05 ao final,
   não aumenta com refinamento; fechamento <1e-9.
   Se equilíbrio falhar, não aplicar feedback sem diagnóstico.
E1 é validação limitada: choque Sedov e atmosfera, não uma
validação de toda a física de jatos. E2 terá protocolo próprio.
