# Retorno do Codex — 20/12/2026

## Push
- Repositório: https://github.com/SamuelCarreraPaes/Portifolio-Samuel
- Branch: [claude/intelligent-cori-3buc00](https://github.com/SamuelCarreraPaes/Portifolio-Samuel/tree/claude/intelligent-cori-3buc00)
- Base main: 55e35519d4774c404a5b99039bc83642f9e09fc5.
- Importação, reprodução e A: b575391ccf58ad5a3eaae38b7f7516319d5334fe.
- O bundle não foi fornecido; importação pelo ZIP, sem inventar os dois commits anteriores.
- Confirmado: 52 arquivos de pesquisa no primeiro commit, nenhum PDF/manuscrito;
  `.vercelignore` da branch contém research/. Main não modificada. O Vercel
  não foi executado/testado. Publicação expressamente autorizada pelo autor.
- Este relatório integra o segundo commit (o próprio hash é obtido pelo GitHub,
  não pode ser inscrito no próprio conteúdo sem circularidade).

## Reprodução (Passo 1)
Dependências instaladas; testes hidro, autorregulação e summarize executados.
Sod: erros [0.00496781450750975, 0.002586925515650096, 0.0014460729191339554, 0.0008239430042416742]; idênticos aos anteriores.
Sedov: 0.5044643784, teoria 0,5; Mach residual
0.0086004832. Autorregulação: diferença relativa máxima
1.865e-14. Sumário reproduz resultados arquivados de 01, 03, 04 e 05;
esses módulos não foram todos reexecutados. Evidência: results/reproduction_audit.json,
hydro_log.txt, self_regulation_log.txt, reproducao_resumo.txt.

## Tarefa A — executada; hipótese sustentada no modelo
Previsão prévia: 06_self_regulation/PREVISAO_GEOMETRIA.md, M_sigma ∝ 1/f_c.
Código geometry_coupling.py; JSON results/geometry_coupling.json e figura.
600 galáxias pareadas, malhas 192²/288², passos 200 e 100 mil anos, controle
sem feedback e iso reproduzem o original a tolerância 1e-10.
A resolução temporal fina/288 fornece:

| Modo | f_rel | M200 (M_solar) | Δlog M previsto | Δlog M medido | Dispersão (dex) |
|---|---:|---:|---:|---:|---:|
| iso | 1.0000 | 2.0842e+08 | -0.0000 | 0.0000 | 0.1726 |
| jet | 0.6676 | 2.7980e+08 | 0.1755 | 0.1279 | 0.1988 |
| precess | 0.6467 | 2.8608e+08 | 0.1893 | 0.1375 | 0.2010 |
| sweep | 0.9067 | 2.2427e+08 | 0.0425 | 0.0318 | 0.1785 |

Mistura: dispersão 0.1965 dex. Componente geométrica
condicional 0.0607 dex, ou
4.38% da variância observada de
referência. Não é a fração de dispersão linear. A direção é robusta nas
duas resoluções, mas o efeito é menor que a previsão analítica. O modo sweep
é sensível à resolução espacial do próprio módulo 04. A geometria é 2D planar,
unidades de código; retenção energética não equivale automaticamente a
transferência de momento, hipótese adotada explicitamente. Nenhuma calibração
após observar os valores. Não prova a hipótese no Universo real.

## Tarefa B — piloto observacional executado; inconclusivo
Fontes, consultas, transformação e limitações em 05_inference/H1_CATALOGOS.md.
VizieR TSV reais: Tempel 2014, 275599 pontos; Hardcastle 2023, 1576 fontes
após seleção no servidor. Cortes: 1503 S/N>5, 1503 PA/coords válidos,
1112 elongadas, 310 massas confiáveis, 13 próximas a menos de 1 Mpc
(h=0,7), 13 com projeção não degenerada. Bins de massa: 4 e 9.
KS p=0,9656, permutação p=0,7433, Watson projetada exploratória kappa=1
(intervalo aproximado -1 a 2). Não há evidência significativa de alinhamento
nem de perpendicularidade; não confundir falta de significância com prova
de isotropia. O PA de estrutura composta não garante jato/AGN. A seleção,
incerteza angular e geometria de inclinação da amostra ainda requerem
validação e amostra maior. Jung 2025 usa DisPerSE DR12 e compara também
eixos ópticos, com seleção diferente; não se trata de replicação.
Código download_h1_catalogs.sh, h1_real_catalog.py; results/h1_real_catalog.json
e log contêm hashes, cortes e estatísticas. Catálogos brutos não versionados.

## Tarefa C — diagnósticos executados; correção física não demonstrada
Módulo 06 ampliado de modo retrocompatível para contabilizar reservatório SN,
massas e perdas; stellar_mass_diagnostic.py; JSON e log correspondentes.
300 galáxias, dois passos temporais; controle com/sem AGN e limite SN
ausente/reciclado. O caso base coincide com robustness.json; fechamento
máximo de massa 7.483e-14.
As frações são medianas separadas e não necessariamente somam 1.
No passo fino:
- base: estrelas 12.99%,
  perdas AGN 69.88%,
  perdas SN 12.73%.
- M_BH/M* mediana base 2.499%,
  sem SN 2.436%,
  com reciclagem SN 2.516%.
- sensibilidade à alimentação: 0.920 sem AGN,
  0.221 com AGN,
  0.129 com AGN e reciclagem,
  0.900 sem AGN com reciclagem.
Diagnóstico: o modelo expulsa gás do único reservatório; reciclar SN (limite
otimista com tempo dinâmico virial) ou eliminar SN não corrige a razão, embora
a autorregulação sobreviva. Não ajustar EPS_STAR. Não incluir massa de disco
para falsamente concordar com uma relação de bojo. Próximo teste físico:
reservatórios de bojo, disco e CGM com reincorporação AGN motivada por
velocidade de escape e dinâmica do halo; validar conservação e comparar bojo
com bojo. O contador legado e_agn usa luminosidade pré-limitador de gás;
não foi empregado nas conclusões novas. Correção desse contador é pendente.

## Pendências e dúvidas
- D: 512²/768² e eventual malha polar não executadas nesta sessão;
  não declarar convergência. Manter o diagnóstico cartesiano anterior.
- E: solver axissimétrico r-z e validação Sedov esférica não implementados.
  Não inferir resultado 3D a partir dos atuais 2D.
- F: manuscrito consolidado bloqueado; C não corrigiu o viés, B é inconclusivo,
  manuscritos não vieram no ZIP efetivamente recebido. Não publicar uma
  conclusão científica definitiva nem manuscrito nesta branch.
- Antes de submissão científica: amostra de rádio AGN morfologicamente verificada,
  maior e seleção congelada; validar projeção condicional e incertezas reais;
  reexecutar os módulos originais restantes e solver 3D/axi conforme necessário.
- Decisão do autor: promover o modelo de reservatórios como próxima etapa e
  considerar repositório privado para versões não publicadas.

## Veredito
A tese do termostato tem suporte no modelo numérico reproduzido. O elo geométrico
tem suporte condicional à parametrização, não validação observacional. O
piloto H1 não discrimina as hipóteses e a massa estelar segue enviesada.


# Continuação C2/C3 — 20/12/2026

Base da execução: a05d979eaa6121f79e07efb2447b5ab602547d25. A inspeção atual localizou o bundle e quatro PDFs de manuscritos em diretórios irmãos da pasta de pesquisa; corrige-se a afirmação anterior de indisponibilidade. Nenhum foi publicado ou aplicado sobre a branch validada.

## C2 — fonte galáctica e disco separados

Protocolo prévio: 06_self_regulation/PROTOCOLO_RESERVATORIOS.md. Código multi_reservoir.py; JSON e log multi_reservoir. Dois passos, 300 galáxias, dez cenários. Testes de orçamento elementar e equivalência aos controles legados passaram; a estabilidade (<0,1 dex nas métricas especificadas) passou nos dez cenários.

| Cenário (dt=100 mil anos) | BH/bojo (%) | M200 (Msol) | Resíduo KH13 bojo (dex) | Sensibilidade |
|---|---:|---:|---:|---:|
| legacy | 2.499 | 2.0668e+08 | 0.907 | 0.221 |
| legacy_no_agn | 4.563 | 1.4702e+09 | 1.108 | 0.920 |
| fountain | 2.622 | 8.5654e+08 | 0.885 | 0.402 |
| fast_return | 2.668 | 1.4133e+09 | 0.848 | 0.655 |
| slow_return | 2.550 | 5.0748e+08 | 0.899 | 0.301 |
| launch_3sigma | 3.619 | 1.3938e+09 | 0.975 | 0.575 |
| launch_6sigma | 3.786 | 8.2495e+08 | 1.036 | 0.364 |
| fountain_disk | 2.622 | 8.5654e+08 | 0.885 | 0.402 |
| no_agn_fountain_disk | 5.179 | 2.3746e+09 | 1.124 | 0.900 |
| sn_only_fountain | 2.516 | 2.3611e+08 | 0.908 | 0.129 |

Nenhum cenário atende aos dois critérios observacionais. O modelo fountain_disk preserva o termostato (sensibilidade 0.402 contra 0.900 no controle pareado), mas a normalização cresce além da banda de referência e o resíduo BH/bojo permanece positivo. A inclusão do disco reduz a razão BH/estrelas totais para 0.999%, porém a razão BH/bojo é 2.622%, igual à do fountain sem disco. Não é correção. A velocidade de escape do modelo simplificado é 4.868 sigma; o caso 6 sigma escapa, 1 e 3 sigma são ligados. A constância vesc/sigma resulta da relação halo–sigma e escala radial impostas; não constitui validação da física de escape. As leis de retorno e potenciais são aproximações.

## C3 — pré-montagem do bojo

Protocolo complementar registrado antes de sua execução em 06_self_regulation/PROTOCOLO_PRE_MONTAGEM.md. Código preassembly_test.py, JSON e log correspondentes. O caso zero reproduz C2; 300 galáxias, dois passos e quatro atrasos com controles correspondentes. Defasagem de acreção motivada qualitativamente por Wild et al. 2010, https://arxiv.org/abs/1002.3156; a supressão abrupta é experimental, não uma inferência do estudo.

| Atraso (Gyr) | BH/bojo (%) | M200 (Msol) | Resíduo KH13 bojo (dex) | Sensibilidade AGN | Sensibilidade controle |
|---|---:|---:|---:|---:|---:|
| 0 | 2.622 | 8.5654e+08 | 0.885 | 0.402 | 0.900 |
| 0.25 | 2.540 | 8.2887e+08 | 0.858 | 0.400 | 0.899 |
| 0.75 | 2.300 | 7.4888e+08 | 0.806 | 0.396 | 0.900 |
| 3 | 1.131 | 4.0726e+08 | 0.479 | 0.380 | 0.900 |

O atraso extremo de 3 Gyr reduz substancialmente o viés, e conserva o efeito regulatório, mas não atende ao critério BH–bojo de 0,29 dex. Não há correção demonstrada. Os quatro atrasos passam pelo teste regulatório pareado; os oito cenários são estáveis temporalmente. Fechamento de massa máximo conjunto C2/C3: 7.949e-14.

## Veredito e próxima etapa

C2/C3 descartam, nos limites das parametrizações testadas, a recirculação simples e o atraso abrupto como soluções suficientes. A acumulação estelar prévia merece estudo com história de formação, acreção e potencial evolutivos, sem ajustar o atraso para obter o valor desejado. D e E permanecem pendentes; F continua bloqueado. Prioridade operacional seguinte: D (convergência da malha numérica 512²/768² conforme custo), enquanto C requer um modelo independente mais realista e H1 exige amostra maior. Nenhum novo resultado é observacional. A igualdade de parâmetros de entrada em C2 e C3 facilita controles, não torna o modelo cosmológico calibrado.

# Continuação D — 20/12/2026

Base: ef53baf490e1927127c411f0112300eb134783ae. Protocolos
`03_bar_inflow/PROTOCOLO_D.md` e `03_bar_inflow/PROTOCOLO_POLAR.md`.
As hipóteses e critérios dos subtestes foram registrados antes das
respectivas execuções; os ajustes D2c e D2d são motivados por falhas
observadas nos subtestes anteriores, não constituem uma avaliação cega.

## D1 — orçamento finito-volume cartesiano

Instrumentação opt-in no solver legado e balanço de cada estágio RK2
em discrete_budget.py. Identidade algébrica com fluxos sintéticos e
regressão de 15 passos com igualdade exata dos estados passaram.
Amostragem em tempos exatos introduz pequena diferença de passos no
experimento em relação ao callback legado; não se alterou a dinâmica
do resolvedor. Janela tardia 1,5–2,5 períodos da barra (t=11,310–18,850).

| Malha / amplitude | Torque discreto D | Torque gravitacional T | abs(D/T) | taxa de sink | fechamento relativo de J |
|---|---:|---:|---:|---:|---:|
| 128² / 0,04 | -0,0074804 | -0,0029203 | 2,5615 | 0,0143148 | -6,62e-16 |
| 256² / 0,04 | -0,0102161 | -0,0045184 | 2,2610 | 0,0102121 | 1,25e-15 |
| 128² / 0 | ver JSON | ~0 | indefinido | 0,0019863 | -3,95e-16 |

Unidades de código. Normalizado pelo J inicial da janela, D/J é
-11,66%, -14,00% e -2,99% respectivamente. A diferença entre o fluxo
integrado estimado por anel e o fluxo exato de face é -0,0013023 em
128² e +0,0036324 em 256²; o estimador pode subestimar ou superestimar
a magnitude do erro. O fechamento de massa/J a ~1e-15 inclui D;
não demonstra conservação física de J na malha cartesiana.
A taxa de sink cai 28,66% (128 -> 256), além do limite de 10%;
abs(D/T) permanece > 2, acima da meta 0,1. Sem barra o torque
gravitacional líquido é praticamente zero; não dividir por ele.
O sink positivo do controle e a perda de J não podem ser atribuídos
ao torque da barra.

512² iniciou, mas foi interrompido de forma controlada pelo limite de
240 segundos (2764 passos, t=7,1711, 38,0% da evolução total, antes da
janela de análise). Seu JSON tem complete=false; não fornece medida
comparável. 384² e 768² não foram executados por custo. Não extrapolar
o resultado para uma resolução não testada. O gate D1 não foi atingido
nas malhas completas; a convergência fina permanece não verificada.

## D2 — protótipo polar com J explicitamente conservado

Solver polar_hydro.py e driver polar_experiment.py. Annulus, isotérmico,
MC, SSP-RK2. D2a (HLL original) falha no critério Mach radial <0,1 em
ambas as malhas. Em D2c, manter fluxo de massa e de momento normal HLL
e usar massa vezes velocidade tangencial upwind para fluxo tangencial.
No teste local de cisalhamento estacionário o fluxo espúrio HLL é -0,04
e o novo é zero; o fluxo físico de estado uniforme também passa.
Não chamar a variante de HLLC completo; choques e estados gerais
precisam ser validados.

| Método | Malha | Mach radial RMS | erro RMS v_phi relativo | erro RMS densidade |
|---|---|---:|---:|---:|
| HLL | 48x64 | 0,291929 | 0,006438 | 0,118937 |
| HLL | 96x128 | 0,106562 | 0,003022 | 0,081835 |
| HLL + contato | 48x64 | 1,70e-13 | 8,25e-15 | 7,37e-14 |
| HLL + contato | 96x128 | 2,07e-13 | 7,43e-15 | 1,17e-13 |

D2c passa o gate Kepler com tolerância de não aumento de 1e-12
(ambos os erros perto de arredondamento). A configuração é densidade
constante em equilíbrio analítico no potencial Kepler, não disco
geral. O teste curto com barra/sem barra tem fechamento de massa/J
<2e-15 nas quatro rodadas. O fluxo interno negativo revela alimentação
não intencional pela fronteira interna: clamp da velocidade no ghost
não garante fluxo numérico de saída. Por isso a implementação inicial
de outflow é substituída apenas em D2d, preservando D2c como controle
de fronteira; os resultados são separados.

## D2d — condição de fronteira de diodo

Se HLL prevê entrada no domínio em uma face radial externa (inclui
o raio interno do anel), aplica-se fluxo refletor, que não transporta massa
ou J. A condição é verificada em cada face e cada estágio. O teste Kepler
é idêntico a D2c (paredes refletoras), e os quatro pilotos passam nos
balanços independentes M/J, com resíduo máximo 1,76e-15. Todos os fluxos
líquidos na fronteira interna passam de entrada não intencional para
saída não negativa.

| Malha | a_m | M pelo raio interno D2c | M pelo raio interno D2d | M_sink D2d |
|---|---:|---:|---:|---:|
| 64x96 | 0 | -1,1470e-5 | +1,5521e-8 | 1,91889e-4 |
| 96x128 | 0 | -1,6623e-5 | +4,1196e-8 | 2,11591e-4 |
| 64x96 | 0,04 | -1,1695e-5 | +2,2623e-8 | 1,99983e-4 |
| 96x128 | 0,04 | -1,6958e-5 | +5,2098e-8 | 2,16564e-4 |

M nas unidades integradas de código. O torque integrado nas rodadas
com barra D2d é positivo (~1,54e-5 e 1,58e-5), e o fluxo pelo raio do
diagnóstico (~0,3) é negativo (entrada). Isso ocorre na rampa inicial,
não demonstra torque líquido negativo ou alimentação tardia. Os limites
de integração são 0,285 e 0,30542, e a área efetiva do sink varia:
não comparar diretamente as taxas como convergência física, nem
equiparar ao domínio cartesiano. O diodo é uma simplificação, não
uma condição física derivada para o buraco negro.

## Veredito / próximas ações

D parcialmente executado: diagnóstico cartesiano sólido, protótipo
polar aprovado no teste de equilíbrio e contabilidade em pilotos
curtos; convergência física e comportamento tardio não demonstrados.
A próxima validação deve incluir:
1. Testes de onda acústica, contato advectado e choque isotérmico
   (solução Riemann de referência), positividade e sensibilidade CFL.
2. Geometria comparável entre resoluções, por exemplo faces alinhadas
   em r=0,06 e r=0,30 usando nr=98/196 com r=[0,04;2]. Sensibilidade
   à fronteira interna, sink e tratamento do eixo; comparar o
   controle sem barra antes de interpretar o sinal líquido.
3. Rodada polar completa com janela 1,5–2,5 e controle pareado, em
   malhas progressivas; exigir fluxos e taxa de sink convergentes.
   Reexecutar 512² no cartesiano sem limite de tempo para confirmar
   tendência, se custo permitir. Não ajustar critérios a posteriori.
4. Tarefa E (solver cilindrico r-z e Sedov esférico), pendente.
C permanece com viés de bojo; B inconclusiva; F bloqueada. Não promover
o solver nem editar/publicar manuscritos como se as hipóteses estivessem
validadas. A regressão desta etapa é restrita aos fluxos e 15 passos,
não uma reexecução completa da antiga suíte hidrodinâmica.

# Continuação D3/D4 — 20/12/2026

Base: 08650c55d5571f056352a28ef440535c0e54eb32. Protocolos antes
de cada subexperimento em PROTOCOLO_D3.md e PROTOCOLO_D4.md,
incluindo o teste adicional D4b registrado depois de observar a
primeira malha D4. Separar diagnóstico exploratório de validação cega.

## D3 — validação por soluções independentes

polar_validation.py: 43 rodadas de fluxo (24 contatos, 3 ondas
lisas não lineares, 16 Riemann incluindo quatro CFL alternativos)
e 3 discos estratificados. Contatos: harness 1D compartilha HLL/MC
com o solver e usa SSP-RK2; ondas/choques: P.rhs polar real num
anel r=1 com movimento radial explicitamente restringido (força
radial externa). Solução analítica isoterma, incluindo curvas de
choque/rarefação (referência:
https://cu-numpde.github.io/fall23/slides/2023-12-06-systems.html).
Comparação com médias de célula de referência; positividade em
todos os estágios dos testes 1D/anel sem uso de piso. A ordem é
estimada entre 128 e 256 pontos. Não é teste de choques radiais
em disco 2D, nem uma demonstração de estabilidade geral.

| Experimento na malha 256, CFL=.35 | L1 rho normalizado | L1 velocidade normalizado |
|---|---:|---:|
| contato liso (ambos sinais, velocidade tangencial / 0,3) | 0 | 5,9e-5 |
| contato descontínuo (ambos sinais, velocidade tangencial / 0,3) | 0 | 0,014981 |
| onda lisa não linear (escala 0,05) | 9,7e-5 | 9,6e-5 |
| tubo isotérmico (densidade 8:1) | 0,003832 | 0,006620 |
| tubo forte (densidade 1000:1) | 0,003383 | 0,073815 |
| colisão | 0,016187 | 0,017428 |
| expansão | 0,008354 | 0,008007 |

A ordem de convergência na onda lisa é 2,036 (rho) e 2,029 (u).
Contato liso upwind: 2,069; descontínuo: 0,851 (não presumir 2ª
ordem em descontinuidades). A maior sensibilidade CFL dos quatro
Riemann é 0,002684 na velocidade do tubo forte. Gates D3a/b passam.

Disco 2D Kepler, rho=r^-1, v_phi=sqrt(1/r-c²), sem piso,
um período orbital. RMS:

| Malha / CFL | Mach radial | erro v_phi | erro rho |
|---|---:|---:|---:|
| 48x64 / .35 | 0,02411285 | 1,41197e-4 | 0,00262695 |
| 96x128 / .35 | 0,00643199 | 3,78564e-5 | 0,00052684 |
| 96x128 / .2 | 0,00643204 | 3,78573e-5 | 0,00052685 |

D3c passa equilíbrio, conservação (resíduos <2e-15), piso nulo e
sensibilidade CFL. A velocidade radial espúria cai 73,3%. O estado
é equilíbrio contínuo com erro de discretização, não um esquema
bem balanceado geral.

## Otimização sem mudança numérica

Eliminar alocação de vetores temporários em cada face no RHS,
mesma aritmética de reconstrução. perf_regression.py: os oito
casos de RHS e trajetória curta são idênticos bit a bit pelos
hashes, incluindo modos, fronteiras e fluxo tangencial. Mediana de
100 RHS em 196x128: 0,30891 s -> 0,23621 s (1,308x); benchmark
local, não garantia para máquinas/execuções diferentes. Reexecutados
os 46 testes D3 após patch; métricas e número de passos idênticos
(excluindo elapsed). Resultados originais e regressão separados.

## D4 — janela tardia completa, duas malhas alinhadas

Quatro rodadas completaram 2,5 períodos, janela analisada
1,5–2,5. Malhas 98x64 e 196x128, faces do sink r=.06 e diagnóstico
r=.30 alinhadas em ambas; domínio r=.04..2. Diodo sem ingresso,
a_m=.04 e controle 0. Taxas/integrais em unidades de código.
O piso de densidade na região central contribui <4,01e-7 da
massa inicial da janela (meta <1e-5); fechamento máximo M/J
3,76e-15. Os controles também capturam massa via sink; não
interpretar captura como taxa de acreção de SMBH observada.

| Malha | Barra | M_sink | M_face inward | T_grav | Delta M (<.30) | Delta J (<.30) |
|---|---|---:|---:|---:|---:|---:|
| 98x64 | não | 0,00520765 | 7,20e-8 | 0 | -0,00573218 | -0,00033518 |
| 98x64 | sim | 0,00294964 | 0,11739483 | -0,00324829 | 0,11437884 | 0,01761475 |
| 196x128 | não | 0,00249439 | 8,51e-9 | 0 | -0,00278609 | -0,00013625 |
| 196x128 | sim | 0,00055063 | 0,06843860 | -0,00444920 | 0,06787815 | 0,00293887 |

Torque físico negativo com barra e influxo positivo na fronteira
r=.30 em ambas as resoluções. No entanto, excesso de sink
(barra menos controle) é -0,00225800 e -0,00194376,
respectivamente. Mesmo incluindo saída pelo raio interno,
excesso de remoção é negativo (-0,00271617 e -0,00222551).
Portanto, os resultados não sustentam aumento de acreção pelo
sink neste intervalo e neste modelo. O gás acumula dentro de
r=.30, junto com J advectado, apesar do torque gravitacional
negativo. No estado final, perfis anulares mostram massa
em .14..20 de 0,235106 (barra) vs 0,065598 (controle) na
98x64 e 0,245804 vs 0,063951 na 196x128: fatores 3,584 e 3,844.
Perfis são instantâneos, não médias. A hipótese de acumulação/
gargalo merece teste de duração, torques locais, instabilidades,
viscosidade física, autogravidade e sensibilidade ao sink.

Critério D4 (diferença absoluta coarse/fine normalizada pela
magnitude fina): excesso sink 16,17%; influxo massa 71,53%;
torque gravitacional 26,99%; influxo angular 183,47%.
Nenhum atinge 10%. O sinal do excesso de sink também reprova.
Não declarar convergência física. A malha 392x256 foi adiada
por custo (e necessidade de diagnosticar primeiro o gargalo).

## D4b — sensibilidade ao centro

Domínio .02..2, 99x64, dr=.02, as mesmas faces .06/.30;
duas células do sink. Par completo barra/controle. Varia
conjuntamente a fronteira e área efetiva do sink, não isola
um parâmetro. Excesso (barra - controle):

| Métrica | D4 base 98x64 | D4b 99x64 | diferença / abs(base) |
|---|---:|---:|---:|
| massa pelo raio .30 | 0,11739475 | 0,11612412 | 1,08% |
| torque gravitacional | -0,00324829 | -0,00308481 | 5,03% |
| influxo J | 0,02102473 | 0,02081636 | 0,99% |
| massa sink | -0,00225800 | -0,00152373 | 32,52% |
| sink + saída interna | -0,00271617 | -0,00153505 | 43,48% |

O sinal negativo do excesso de remoção persiste, mas sua
magnitude depende do centro; nesta comparação em resolução
radial fixa o influxo a .30 é muito mais estável. Não confundir
a pequena diferença D4b com convergência em resolução (D4 falha).
Fechamento de massa/J <2e-15. Não reajustar a fronteira/sink
com o propósito de forçar a hipótese.

## Veredito e continuidade

D3 aprovado para testes especificados, com 46 reexecuções
idênticas nas métricas após otimização; D4 completo nas duas
malhas, REPROVADO no gate científico e sem base para promover
a hipótese de acreção. D4b comprova sensibilidade numérica/
de modelagem central nas condições testadas. A próxima fase
deverá separar transporte em escalas galácticas, armazenamento
em anel e transferência para escalas não resolvidas, com
uma lei física de transporte angular e testes de convergência
em resolução/duração. Testes de Riemann radiais/2D continuam
úteis. E (r-z e Sedov esférica) pode avançar de forma independente,
sem tratar este diagnóstico como validação da acreção. C ainda
enviesada, B inconclusiva, F bloqueada.
Checkpoints binários D4 foram guardados localmente em data/
para verificação/reinício e não enviados ao repositório. Os
perfis derivados, resultados JSON, logs, protocolos e código
permitem reproduzir as rodadas. Não editar nem publicar manuscritos.

# Continuação D5/E — 20/12/2026

Base f56439bc5fe3ef1f2024b67770b2f31d6bfe6b0c.
Protocolos prévios D5, E1, E2 em PROTOCOLO_D5.md,
02_hydro/PROTOCOLO_E.md e 04_feedback_geometry/PROTOCOLO_E2.md.
Nenhuma calibração observacional nova.

## D5a — cisalhamento radial conservativo

Implementação polar_viscosity.py separada de polar_hydro.py.
Fluxo radial de momento angular F_v=-r³ Sigma nu dOmega/dr,
Sigma de face harmônica, nu=alpha c_s²/Omega_circ;
torque viscoso nulo nas fronteiras. Lei experimental de tensão
r-phi, não viscosidade Navier–Stokes completa; sem tensões
normais, aquecimento explícito (isotérmico), MHD, SG.
Referências: Lynden-Bell & Pringle (1974), DOI 10.1093/mnras/168.3.603;
Kim & Stone (2012), https://arxiv.org/abs/1204.0073.
Motivação qualitativa, não reprodução de MHD.

viscosity_validation.py: sólido sem fluxo, fluxo positivo para
Omega decrescente, dissipação não negativa, difusão analítica
J1(kr)/r exp(-nu*k²*t) em anel com torque zero nas faces.
Erros L1 relativos 6,04246e-4, 1,51048e-4, 3,77614e-5
em 32/64/128; ordem 2,00002. CFL fino .2 vs .4: 3,826e-10
de diferença relativa. Energia rotacional decresce em cada passo;
J global fecha <2e-15. Quatro regressões invíscidas bit a bit.
Também reproduzimos todos os campos do orçamento D4 (98x64,
ambos modos) exatamente na janela 1,5–2,5 para alpha=0.
Gate D5a passa.

## D5b — oito cenários a cinco períodos (duas janelas)

98x64: 3 alphas, barra/controle. 196x128: alpha=1, barra/controle.
Todos os oito atingiram 5 períodos; os dois finos foram
retomados dos checkpoints de 2,5 períodos, cópias intermediárias
JSON preservadas. Checkpoints locais não publicados. Todas
as janelas fecham M/J <1e-9 e piso relativo <1e-5.
Tabela de captura M_sink integrada por janela (unidades de código):

| malha | alpha | janela | controle | barra | excesso |
|---|---:|---|---:|---:|---:|
| 98x64 | 0 | 1,5–2,5 | .00520765 | .00294964 | -.00225800 |
| 98x64 | .1 | 1,5–2,5 | .00644875 | .00502129 | -.00142746 |
| 98x64 | 1 | 1,5–2,5 | .12226917 | .11891561 | -.00335355 |
| 196x128 | 1 | 1,5–2,5 | .12112629 | .08921055 | -.03191575 |
| 98x64 | 0 | 4–5 | .00017057 | .00009636 | -.00007421 |
| 98x64 | .1 | 4–5 | .00768318 | .01371586 | +.00603268 |
| 98x64 | 1 | 4–5 | .18703028 | .24380566 | +.05677538 |
| 196x128 | 1 | 4–5 | .18579969 | .22608619 | +.04028650 |

A janela antiga mostra excesso negativo para todos os alphas
testados, inclusive quando a viscosidade eleva muito a captura
em ambos os modos. Na janela 4–5 o excesso positivo aparece
para alpha=.1 e 1 na malha grossa e para alpha=1 na fina.
Para alpha=1 a barra aumenta captura 30,36% (grossa) e 21,68%
(fina) na janela tardia. Para .1 o aumento é 78,52% na grossa;
não há resultado fino para .1, não chamar de convergência.
Interação versus alpha=0 explicitada em d5_audit.json.
Na malha fina tardia, excesso de massa entrando em .30
é +.06471877, torque gravitacional -.00566874, excesso de
massa armazenada +.02443227, excesso J advectivo de entrada
-.00509448; fluxo viscoso de J para fora é .03523573 (barra)
e .05083900 (controle). Fluxo físico parametrizado não é
torque externo; J advectivo contém a discretização hidro.

Gate D5b REPROVADO: para alpha=1, janela antiga, excesso
negativo e diferença relativa coarse/fine 89,49% no sink;
janela tardia, sinais concordam, mas diferença sink 40,93%,
fluxo de entrada 16,19%, torque 20,58% (todos >10%).
O sinal tardio constitui evidência qualitativa dentro deste
modelo, não estimativa convergida de acreção. Alpha=1 é
extremo, não calibrado. Nenhuma terceira malha, nenhum
MHD/autogravidade, nenhuma inferência observacional.
Próximo D: convergência alpha=.1 e duração de vários tempos
viscosos, estudar stress tensor completo, física central e limites
de sink; não calibrar alpha para obter sinal desejado.

## E1 — solver Euler axisimétrico

02_hydro/axisym_hydro.py, axisym_validation.py. Volumes 3D
do hemisfério, HLL/MC/SSP-RK2, energia total gas+Phi, fluxo
de massa e energia nas fronteiras, sem piso; equador refletor,
eixo com área zero. Não representa precessão nem rotação.
Uniforme estático, Sedov esférico e atmosfera logarítmica.
Sedov referência R=1.15*t^.4; Rosswog 2020,
https://academic.oup.com/mnras/article/498/3/4230/5897370 .
Energia depositada .5 hemisférica, total esférica 1.

| malha | expoente | erro RMS raio | máximo desvio angular RMS |
|---|---:|---:|---:|
| 80x80 | .384469 | 4,833% | 1,405% |
| 160x160 | .391032 | 2,831% | .740% |

Fechamento máximo M/E 8,88e-16 (Sedov); todos os gates
passam. Atmosfera t=1.2, Mach RMS .00108151 (80) e .00031849
(160), com fechamento máx. 1,65e-16. Não há pisos.
Após fallback E2 descrito abaixo, ambos E1 repetidos:
todos os campos numéricos idênticos (excluindo tempos e
campo extra fallback_steps=0). E1 aprovado para os testes,
não validado para jatos frios de alto Mach.

## E2 — tentativa fatorial e bloqueio de positividade

04_feedback_geometry/axisym_feedback.py: 2x2 térmico/cinético
e esfera/cilindro, mais controle em cada malha, potência e
massa iguais, normalização de energia potencial de massa
adicionada explícita. Controle e iso térmico concluídos
nas duas resoluções. Resultados parciais e logs e2_80/e2_160,
não há pares completos para contraste. Iso térmico R=.5
retenção corrigida pode ser consultada nos respectivos JSONs
mas não comparada com jato não executado. Iso cinético
falha nas duas malhas por colapso de passo. Diagnóstico
80: t=.031887859, pressão 3,2078e-13, 281 rejeições.
Hipótese MUSCL de alto Mach: fallback de passo inteiro
para HLL de primeira ordem quando estágio inválido sem
piso, pré-registrado em E2a. Reexecutado 80: avança até
t=.253846997, 563 passos, 66 fallback, 266 rejeições,
pressão 1,53e-16; volta a falhar. Não promover E2 nem
completar por injeção de energia artificial. O fallback
permanece como implementação experimental; E1 não o usa.
Diagnóstico sem gravidade (mesmo perfil de densidade/pressão,
que deixa de ser hidrostático): iso cinético 80 completa
1,2, 8159 passos, 256 fallback/rejeições, pressão mínima
final .00012650, fechamento M/E <5e-15. Isso indica
dependência do potencial/estado gerado por ele, não prova
que o acoplamento gravitacional discreto é a única causa.
Arquivos e2_diagnostic_log e e2_fallback_diagnostic_log
documentam falhas; e2_nogravity_diagnostic.json e e2_audit.json
consolidam. Prefixos locais de traceback removidos na
publicação, mantendo mensagens de erro e valores.
E2 bloqueado. Próxima intervenção: investigar o trabalho
gravitacional discreto em escoamento frio e teste
gravitacional de queda livre com energia interna conservada
e positividade; derivar acoplamento consistente de força e
trabalho, validar em alta Mach sem adição de energia artificial,
repetir E1 e E2 completos. C e B não resolvidos, F bloqueado.
