# E2 — geometria de feedback em volumes axissimétricos reais
Pré-registro após E1 aprovado, antes de E2. A comparação planar
original mistura forma espacial e modo térmico/cinético.
Fatorial exploratório 2x2 com controle sem fonte:
iso_thermal, iso_kinetic, jet_thermal, jet_kinetic.
A esfera é fonte central de raio .05, cilindro bipolar r<.025,
|z|<.05; dimensões fixas, faces cilíndricas alinhadas em 80/160.
As fontes têm mesmo P_full=.25, V_eq=5, Mdot_full=2P/V²=.02,
t_on=.4, t_end=1.2; simular hemisfério, metade P e Mdot.
Energia cinética injetada em esfera ao longo da direção radial
esférica, cilindro ao longo de z; térmica recebe massa e energia
sem momento. Energia potencial da massa adicionada contabilizada
EXPLICITAMENTE; mesma atmosfera/potencial de E1. Igual energia
e massa físicas, não necessariamente igual volume e densidade
de injeção. A geometria e o tamanho/volume da fonte ainda são
acoplados neste desenho. Sem refrigeração, MHD, GR, autogravidade,
precessão ou modelo de jato relativístico.
Malhas 80x80, 160x160 em r,z=[0,1], CFL=.3. Controle correspondente
em cada resolução. Balanços de M e E_total incluindo Phi e fluxo
nas fronteiras <1e-9, estados positivos, sem piso. Medir
energia retida dentro de raios .3,.5,.9 e domínio, cinética/termal
separadas, fluxo extra para fora, massa central, Mach/velocidade
RMS (não turbulência) e anisotropia de temperatura (volume
ponderado no shell .1–.5). Normalizar por energia injetada
HEMISFÉRICA .05; duplicar hemisfério não muda frações.
Definir retenção bruta = (E_R - E_R_control)/E_inj,
e convenção igual ao módulo legado: subtrair também E_phi_inj
(energia potencial negativa da massa injetada) do numerador
para cada esfera que contém o injetor. Mostrar ambas, não
interpretar a segunda como única partição local. No domínio
inteiro corrigido + escape deve ser ~1.
Gate do contraste de geometria: em R=.5, diferença iso-jet
>0.05 em ambas as resoluções e diferença do contraste <=0.10
absoluta para cada modo energético, na direção iso>jet. Se
sinal/magnitude variar com forma de injeção ou resolução,
não promover generalização de retenção. Comparação original
iso térmico vs jato cinético também reportada, não isola causa.
Não usar essa simulação idealizada para validar feedback AGN
observacionalmente nem para inferir resultados de precessão.

## E2a — reparo numérico após falha da injeção cinética
Registro antes de reteste. E2 HLL+MC reprovou em iso_kinetic
(ambas as malhas, logs originais preservados). Diagnóstico 80:
t=.031887859, pressão mínima 3.21e-13, rho=.12210 na célula
i=1,j=3, 281 rejeições, dt≈8.51e-13; a evolução se aproxima
de energia térmica zero. Não acrescentar pressão/energia
artificial nem energia térmica à fonte cinética. Hipótese:
reconstrução MUSCL em células frias de alto Mach pode produzir
derivada incompatível com positividade. Testar fallback
conservativo de passo inteiro: se estágio/estado final
inválido, refazer ambos os estágios com fluxos de primeira
ordem (HLL constantes por célula) no mesmo dt, depois reduzir
dt se ainda inválido. Contar passos fallback e rejeições;
nenhum piso. Mantém gravidade, fonte e fluxo na fronteira.
Se falhar novamente registrar bloqueio. Reexecutar E1 com
a variante; métricas de E1 devem permanecer idênticas exceto
tempo, e nenhuma necessidade de fallback em E1.
Se passar, repetir TODAS as cinco geometrias em ambas as
malhas (inclusive térmica) para comparação homogênea.

## E2a resultado e diagnóstico adicional
Fallback permitiu avançar iso_kinetic 80 até t=.253847
(563 passos, 66 fallback, pressão ~1.53e-16), mas também
colapsou. E2 fatorial permanece bloqueado; não promover
patch nem os contrastes E2. Diagnóstico antes de rodar:
repetir só iso_kinetic 80, com mesmo perfil inicial rho,p e
fonte, desligando gravidade e Phi. O perfil não está em
equilíbrio sem gravidade; este é apenas um teste de isolamento
numérico, NÃO comparação científica do feedback. Se passar,
implica dependência da presença da gravidade/estado que ela
gera, não prova mecanismo único. Se não passar, a falha não
se restringe ao acoplamento gravitacional. Não mudar o
protocolo E2 nem inserir piso de pressão para obter resultado.
