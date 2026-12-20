# Simulações para o arcabouço "Regulação Dinâmica Multi-escala por SMBHs"

Código, simulações e resultados que testam numericamente os manuscritos
*Multi-Scale Dynamic Coupling by Supermassive Black Holes* e
*Vectorial AGN Feedback as a Multiscale Regulator* (S. Paes, 2026).

## Critério usado

Dois tipos de verificação, que não podem ser confundidos:

1. **Validação do código.** Cada código só é usado depois de reproduzir
   soluções analíticas conhecidas (precessão Lense–Thirring, problema de
   Riemann exato, explosão de Sedov, equilíbrio hidrostático, conservação de
   energia e massa). Quando um teste falhou, o código foi corrigido. Todas as
   correções estão registradas abaixo e nos comentários do código.
2. **Teste das hipóteses do manuscrito.** Com os códigos já validados, as
   previsões do modelo foram simuladas e **os resultados são relatados como
   saíram**, inclusive quando não confirmam a hipótese. Nenhum parâmetro foi
   ajustado para forçar concordância com a teoria.

Reprodução completa: `./run_all.sh` (cerca de 1 h em 4 núcleos). Resumo dos
números: `python3 summarize.py`.

---

## Módulo 01 — Precessão Lense–Thirring (`01_lense_thirring/`)

**O que faz.** Integra órbitas de partículas-teste com a aceleração
gravitomagnética pós-newtoniana completa (sem impor nenhuma fórmula de
precessão) e **mede** a precessão nodal. Depois compara a medida com a Eq. 9
dos manuscritos de 2026, Ω_LT = 2a\*G²M²/(c³r³).

**Validação.** 20 órbitas (r = 15–60 R_g, a\* = 0,3–0,9, inclinação de 10–80°,
e = 0–0,5). Erro máximo de **1,6%** nas circulares e **1,9%** nas excêntricas.
O erro residual escala com ε = Ω_LT/Ω_K e tende a zero. Isso é o esperado,
porque a fórmula analítica é de 1ª ordem em ε (`figures/lt_validation.png`).

**Correção feita no caminho.** A 1ª versão deu erros de até 6,7%. O
diagnóstico: a força LT tem componente radial ∝ cos i, e com a velocidade
kepleriana pura a órbita nascia excêntrica. Resolvida a velocidade circular
com a força LT incluída, o erro caiu para 1,6%.

**Resultados para o manuscrito.**
- A Eq. 3 da *Revisão 7* (Ω = 2Ga\*M/(c²r³)) está **dimensionalmente errada**.
  O script mostra que o "valor" dela muda por um fator 10⁴ ao trocar cgs por SI.
  As Eqs. 7–11 das versões de 2026 estão corretas.
- **Período de precessão rígida do disco** (a\* = 0,9, Σ constante, r_in = 6 R_g):

  | M_BH [M☉] | r_out = 50 R_g | 200 R_g | 1000 R_g |
  |---|---|---|---|
  | 10⁶ | 2,6 dias | 0,18 ano | 9 anos |
  | 10⁸ | 0,7 ano | 18 anos | 915 anos |
  | 10⁹ | 7 anos | 183 anos | 9150 anos |

  Esses períodos são **10²–10¹⁰ vezes menores** que a vida de um jato
  (10⁶–10⁸ anos). Se o jato seguisse a precessão LT do disco (Eq. 16), os
  jatos em kpc seriam helicoidais com milhares de voltas, e não guardariam
  memória de direção. Para que H1 (alinhamento com filamentos) e H3
  (coerência) sejam possíveis, o eixo do jato precisa ser fixado pelo **spin do
  buraco negro**, por exemplo com o disco interno alinhado por
  Bardeen–Petterson, e não pelo disco em precessão. Esse ponto precisa entrar
  explicitamente no texto.

## Módulo 02 — Código hidrodinâmico 2D (`02_hydro/`)

Volumes finitos, reconstrução linear com limitador MC, solver HLLC/HLL e
SSP-RK2, com gravidade externa e termos-fonte. Acelerado com numba.

| Teste | Resultado |
|---|---|
| Sod contra a solução exata de Riemann | L1 = 5,0 → 2,6 → 1,4 → 0,8 ×10⁻³ (ordem 0,8–0,9, típica com descontinuidades) |
| Sedov–Taylor 2D | R ∝ t^**0,5045** (teoria 0,5); energia conservada a 9×10⁻¹⁶; anisotropia de malha 2% |
| Equilíbrio hidrostático | velocidades espúrias < Mach 0,009 após 5 tempos de cruzamento |

## Módulo 03 — Inflow por torque de barra (`03_bar_inflow/`)

Disco de gás isotérmico (Mach ≈ 12) num potencial com barra m = 2 em rotação,
com um sumidouro central. Amplitudes a_m = 0 (controle), 0,01, 0,02, 0,04 e 0,08.
Testa a Eq. 1 do artigo vetorial, Ṁ ≃ ε_T |a_m| Σ R² Ω.

- **Ṁ ∝ a_m^1,03** depois de descontar o controle (bruto: a_m^0,93). A
  dependência **linear** suposta na Eq. 1 está confirmada (`figures/bar_inflow.png`).
- **ε_T não é constante.** Em R = 0,2 R_b ele é estável, ε_T = 0,29 ± 0,05 em
  todas as amplitudes. Em R = 0,3 cresce com a_m (0,6 → 1,5). Em R = 0,4 oscila
  de sinal. A Eq. 1 precisa especificar **em que raio** ε_T é calibrado, ou
  usar ε_T(R).
- **Eq. 5 corrigida.** O torque medido pela força, ρ(x g_y − y g_x), bate com
  −Σ ∂Φ/∂φ até 10⁻¹⁴. Para L_z específico, a forma correta é
  dL_z/dt = −∂Φ/∂φ, sem o fator Σ das Eqs. 4–5 do manuscrito.
- **Limitação que agora tem número.** O controle sem barra também acreta, por
  transporte **numérico** de momento angular. O balanço de massa fecha em 0,08%
  no controle, o que prova que o estimador está certo. Dentro de R = 0,3, porém,
  o "torque numérico" é 3,0× / 1,5× / 1,4× o torque gravitacional em
  128² / 256² / 384². Ele cai com a resolução, mas **não converge** nesse
  intervalo. A sensibilidade à viscosidade artificial que o manuscrito cita
  como limitação é real e dominante na região interna em malha cartesiana.
  Para avançar, é preciso uma malha polar ou AMR.

## Módulo 04 — Geometria do feedback a potência fixa (`04_feedback_geometry/`)

Testa a **previsão 6.4** (feedback anisotrópico não é equivalente ao
isotrópico a potência fixa). Atmosfera em equilíbrio e mesma energia e massa
injetadas em todos os modos. Duas resoluções. Energia conservada a 1,000–1,008.

| Modo (288²) | f acoplada r<0,3 | f acoplada r<0,5 | f escapou | Δln K núcleo | σ_v (r<0,5) |
|---|---|---|---|---|---|
| térmico isotrópico | 0,77 | 0,73 | 0,27 | 1,08 | 0,48 |
| jato fixo | 0,52 | 0,48 | 0,58 | 0,48 | 0,39 |
| jato precessante (±35°) | 0,50 | 0,46 | 0,56 | 0,54 | 0,39 |
| jato girando 360° | 0,70 | 0,68 | 0,35 | 0,92 | 0,46 |

- **A previsão 6.4 é sustentada.** Com a mesma potência, a fração de energia
  retida no núcleo varia de 0,50 a 0,77, e o aumento de entropia central varia
  por um fator ~2.
- **A afirmação da Discussão do manuscrito não se sustenta como está.**
  "Jatos precessantes acoplam mais" vale **apenas para reorientação ampla**.
  Uma precessão de ±35° é indistinguível do jato fixo; os dois perfuram a
  atmosfera e ~57% da energia escapa.
- **Limitações:** 2D planar (jatos são lâminas); unidades de código, sem
  calibração para aglomerados reais; o modo isotrópico tem instabilidades
  semeadas pela malha (simetria de 4 lóbulos), que respondem pela variação
  0,81 → 0,77 entre resoluções.

**Correções feitas no caminho.**
1. A injeção térmica sem massa colapsou o passo de tempo. Agora todos os modos
   recebem a mesma carga de massa.
2. O fechamento de energia dava 0,82 **independentemente da resolução** (e 1,0000
   sem gravidade). A causa era a energia potencial da massa injetada no fundo do
   poço, que não estava contabilizada.
3. Com CFL 0,35, o piso de pressão criava 5% de energia no modo "sweep". Com
   CFL 0,2 isso cai para 0,3%, e o resultado físico muda menos de 1%.

## Módulo 05 — Inferência para H1 e H2 (`05_inference/`)

O pipeline do artigo vetorial e o pipeline corrigido rodam sobre **os mesmos
dados simulados**, com N = 400 como no artigo e cobertura medida em 60–100
realizações independentes.

### H1 — alinhamento jato-filamento (`figures/h1_projection_bias.png`, `figures/h1_corner_corrected.png`)
O LOFAR mede ângulos **projetados**. Em isotropia, ⟨cos ψ⟩ = 2/π ≈ 0,637, e não 0,5.

| Cenário | Verdade | Pipeline do artigo (Eq. 4 + Eq. 6) | Pipeline corrigido (verossimilhança projetada) |
|---|---|---|---|
| isotrópico | β = 0 | β = **0,36** em média (falso alinhamento), cobertura de β: **0%** | β = −0,02 em média, cobertura de 66% |
| alinhado | α = 0,8 | α = **0,38** em média, cobertura de α: **0%** | α = 0,84 ± 0,12, cobertura de 70% |

Com N = 400, a incerteza real em α é **±0,12, e não ±0,05**, como afirma o
artigo. Há um viés de +0,04 por amostra pequena, que desaparece com N = 1500
(−0,007 ± 0,012). Correção feita no caminho: a tabela de verossimilhança por
Monte Carlo passou a usar números aleatórios comuns, o que elevou a cobertura
de 53% para 70%.

### H2 — V/σ × λ_Edd (`figures/h2_bias.png`, `figures/h2_corner_corrected.png`)

| Cenário (60 mocks, N = 400) | Verdade γ | Artigo (Eq. 6) | Corrigido (erros em x + confundidor M\*) |
|---|---|---|---|
| efeito real | −0,30 | −0,21 ± 0,02 (atenuado), cobertura **0%** | −0,301 ± 0,022, cobertura 70% |
| sem efeito, com confundidor | 0 | **+0,115** ± 0,013 (espúrio), cobertura **0%** | −0,001 ± 0,019, cobertura 65% |

Os números do artigo vetorial (γ ≈ −0,79 ± 0,04, ⟨τ⟩ ≈ 38) **não vêm deste
código** e devem ser substituídos. A figura "Corner Plot Placeholder" pode ser
trocada por `figures/h2_corner_corrected.png` ou `figures/h1_corner_corrected.png`,
deixando claro que são testes com dados simulados.

## Módulo 06 — Autorregulação buraco negro ↔ galáxia (`06_self_regulation/`)

Modelo de uma zona com 600 galáxias (σ = 60–350 km/s). Inclui chegada de gás
do halo com flutuações, formação estelar, ventos de supernova, alimentação
estocástica do buraco negro limitada por Eddington e três variantes de
feedback (nenhum, momento de King 2003, energia de Silk & Rees 1998). Nenhuma
relação M–σ é imposta. Cada galáxia recebe uma eficiência de alimentação ε_BH
sorteada num intervalo de 100×. (`figures/self_regulation.png`)

| Variante | Inclinação M–σ | d log M_BH / d log ε_BH | Dispersão | M_BH (σ = 200 km/s) |
|---|---|---|---|---|
| sem feedback | 3,97 | **+0,94** | 0,56 dex | 1,5×10⁹ |
| momento | 4,02 | **+0,23** | 0,17 dex | 2,1×10⁸ |
| energia (ε_f = 0,05) | 3,51 | +0,02 | 0,23 dex | 2,5×10⁶ |
| observado (Kormendy & Ho 2013) | 4,38 | — | 0,29 dex | 3,1×10⁸ |

- **A inclinação σ⁴ não prova autorregulação.** O controle sem feedback também
  dá ~4, porque o gás disponível já escala com o halo e os ventos de supernova
  pesam mais em galáxias pequenas.
- **O teste que discrimina é o do termostato.** Sem feedback, a massa final do
  buraco negro acompanha a eficiência de alimentação (+0,83 a +0,94). Com
  feedback por momento, fica quase insensível (+0,08 a +0,42). O resultado
  **sobrevive a todas as variações de parâmetros** testadas em
  `robustness.py` (vento de SN, fração de gás, eficiência estelar, semente).
- **Normalização sem ajuste:** o feedback por momento dá M_BH(200 km/s) =
  0,7–5,5×10⁸ M☉ conforme os parâmetros, contra 3,1×10⁸ observado e
  3,7×10⁸ pela fórmula de King. Com ε_f = 0,05, o feedback por energia é forte
  demais e trava o crescimento.
- **A regulação é um teto, não um alvo.** Buracos negros mal alimentados ficam
  abaixo da relação, porque não chegam ao equilíbrio no tempo disponível.
- **Ciclos:** depois de ~3 bilhões de anos o buraco negro estabiliza e o AGN
  fica ativo (λ > 0,01) em ~7% do tempo.
- **Falha do modelo:** M_BH/M\* sai entre 0,6% e 9,6%, contra ~0,1–0,5%
  observado. O modelo de uma zona forma estrelas de menos. Os números de massa
  estelar não devem ser usados.

---

## Correções a fazer nos manuscritos

1. Eq. 5: `dL_z/dt = −∂Φ/∂φ` para L_z específico (ou usar densidade superficial de momento angular).
2. Eq. 15: para fluxo cinético, ṗ = 2Ė/v_out (ou definir v_out de forma que absorva o fator 2).
3. Eq. 26 e H1: a hipótese nula para ângulos projetados é uniforme em ψ, com ⟨cos ψ⟩ = 2/π.
   Usar a verossimilhança projetada (`05_inference/h1_alignment.py`).
4. H2: modelar o erro em λ_Edd e incluir M\* como covariável (`05_inference/h2_kinematics.py`).
5. Discussão: separar precessão de pequena amplitude (sem efeito) de reorientação ampla (efeito real).
6. Seção LT: argumentar por que o eixo do jato não segue a precessão do disco (módulo 01).
7. Eq. 1 (artigo vetorial): especificar o raio de calibração de ε_T.
8. Retirar todos os números de "resultado" que não venham de código executado
   (Revisão 7: 88% de alinhamento, M ∝ σ^4,7, V/σ ≥ 3; artigo vetorial: γ = −0,79).

## O que este pacote NÃO faz

- **GRMHD (BHAC) e simulações cosmológicas (AREPO/GADGET-4)** exigem
  supercomputador e não foram executadas. Os módulos aqui testam os elos do
  modelo que são acessíveis em uma máquina comum.
- As simulações são 2D e em unidades de código. Os resultados quantitativos
  servem para comparar cenários entre si, não para prever valores observados.

## Continuação de 20/12/2026

Consultar `RETORNO_CODEX.md` para reprodução, resultados novos e limitações.
- Tarefa A: ligação parametrizada de geometria e autorregulação testada.
- Tarefa B: piloto com catálogos observacionais reais, inconclusivo.
- Tarefa C: diagnóstico de orçamento de massa; razão M_BH/M* não corrigida.
- D/E/F permanecem pendentes; nenhuma alegação de validação observacional.

## Continuação C2/C3 — reservatórios e separação temporal

`06_self_regulation/PROTOCOLO_RESERVATORIOS.md` e
`06_self_regulation/PROTOCOLO_PRE_MONTAGEM.md` documentam os cenários e
os critérios antes de suas respectivas execuções. Os novos experimentos
são independentes do módulo 06 legado, cuja reprodução é usada como
teste de regressão. Execute C2 antes de C3:
`python 06_self_regulation/multi_reservoir.py`;
`python 06_self_regulation/preassembly_test.py`.
Ver resultados e limites em `RETORNO_CODEX.md`.

## Continuação D — momento angular e malha polar

D1 instrumenta os fluxos do solver cartesiano sem alterar seu avanço e
separa torque gravitacional, torque discreto e erro de medição no anel.
D2 é um protótipo conservativo polar, não substitui automaticamente o
solver validado em outros testes. Protocolos e critérios:
`03_bar_inflow/PROTOCOLO_D.md`, `03_bar_inflow/PROTOCOLO_POLAR.md`.

Reprodução isolada (da raiz deste pacote):

```sh
NUMBA_NUM_THREADS=3 python 03_bar_inflow/discrete_budget.py --n 128 --output results/d_budget_128.json
NUMBA_NUM_THREADS=3 python 03_bar_inflow/discrete_budget.py --n 128 --a 0 --output results/d_budget_128_control.json
NUMBA_NUM_THREADS=3 python 03_bar_inflow/discrete_budget.py --n 256 --output results/d_budget_256.json
# Execução longa; sem --max-seconds completa a janela solicitada.
NUMBA_NUM_THREADS=3 python 03_bar_inflow/discrete_budget.py --n 512 --max-seconds 240 --output results/d_budget_512.json
# HLL padrão e variante de transporte tangencial em arquivos separados.
python 03_bar_inflow/polar_experiment.py --output results/d_polar.json
python 03_bar_inflow/polar_experiment.py --contact --output results/d_polar_contact.json
python 03_bar_inflow/polar_experiment.py --contact --diode --output results/d_polar_diode.json
```

Os resultados D1 e D2 não tornam as taxas físicas de acreção publicáveis
como validadas. Ver `RETORNO_CODEX.md` para o veredito, limites e próximos testes.

Verificação dos artefatos D: `python 03_bar_inflow/audit_d.py` (resultados em `results/d_audit.json`).

## D3/D4 — validação e convergência polar alinhada

Protocolos: `03_bar_inflow/PROTOCOLO_D3.md`,
`03_bar_inflow/PROTOCOLO_D4.md`. D3 usa referências analíticas
independentes e não as taxas de alimentação da própria simulação.
Reproduzir:

```sh
python 03_bar_inflow/polar_validation.py --suite flux --output results/d3_flux_repro.json
python 03_bar_inflow/polar_validation.py --suite disk --output results/d3_disk_repro.json
python 03_bar_inflow/perf_regression.py --output results/d4_perf_repro.json --compare results/d4_perf_before.json
# D4: checkpoints locais não publicados; usar novo caminho ou --resume
for n in 98 196; do
  for a in 0 .04; do
    python 03_bar_inflow/polar_convergence.py --nr "$n" --nphi "$((n*64/98))" --am "$a" \
      --checkpoint "data/d4_${n}_${a}.npz" --output "results/d4_${n}_${a}_repro.json"
  done
done
```

O benchmark de desempenho é sensível à máquina e à concorrência.
A conformidade numérica, não o tempo, é o requisito de regressão.
A condição de diodo e o raio efetivo do sink não são modelos físicos
validados da região SMBH. Ver o retorno técnico.

Teste adicional de sensibilidade do centro:
`python 03_bar_inflow/polar_boundary.py --am .04 --output results/d4b_99_bar_repro.json`
e repetir com `--am 0`. Ele altera o domínio interno e a área do sink,
não isola uma única condição física. `audit_d34.py` verifica os
artefatos registrados e os critérios; `polar_radial_profiles.py` gera
perfis instantâneos dos checkpoints D4 locais, não médias temporais.

## D5 e E — transporte viscoso experimental e r-z

```sh
python 03_bar_inflow/viscosity_validation.py --output results/d5_validation_repro.json
python 03_bar_inflow/viscosity_experiment.py --nr 98 --nphi 64 --am .04 --alpha .1 --periods 5 \
  --checkpoint data/d5_example.npz --output results/d5_example_repro.json
# repetir com controles --am 0, alpha 0 e 1; malha fina 196x128, alpha 1.
# --resume permite estender checkpoint de 2.5 a 5 com os mesmos parâmetros.
python 03_bar_inflow/audit_d5.py
python 02_hydro/axisym_validation.py --suite sedov --output results/e1_sedov_repro.json
python 02_hydro/axisym_validation.py --suite atmosphere --output results/e1_atmosphere_repro.json
```

E2 é código experimental bloqueado, não execução de feedback validada.
`04_feedback_geometry/axisym_feedback.py` pode interromper no caso
cinético. Os resultados originais e logs e2_80/e2_160 se referem
ao solver prefixo E2 antes do fallback; o código atual contém a
tentativa de fallback. O diagnóstico sem gravidade executa por
`python 04_feedback_geometry/axisym_diagnostic.py results/e2_nogravity_repro.json`.
A versão pré-fallback está preservada em
`02_hydro/axisym_hydro_e1_reference.py` e
`04_feedback_geometry/axisym_feedback_e1_reference.py`;
os arquivos de E1 original e regressão e2_audit.json preservam
as evidências. Leia os protocolos e RETORNO_CODEX.md.
