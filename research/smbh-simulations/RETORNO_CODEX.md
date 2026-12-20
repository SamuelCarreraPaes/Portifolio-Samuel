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
