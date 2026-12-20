# Passagem para o Codex — simulações SMBH multi-escala

Este arquivo tem tudo o que é preciso para continuar o trabalho num novo
ambiente. A seção 1 é o prompt para colar no Codex; as demais são a
referência que ele deve ler.

---

## 1. Prompt para colar no Codex

```
Você vai continuar um projeto de pesquisa em astrofísica que já tem código
validado e resultados. Antes de qualquer coisa, leia por completo:
  research/smbh-simulations/CODEX_HANDOFF.md   (este arquivo: contexto, regras e tarefas)
  research/smbh-simulations/README.md          (relatório com todos os resultados)

PASSO 0 — Colocar o trabalho no GitHub
O trabalho foi feito numa sessão sem acesso ao GitHub. Ele chega como
smbh-simulations.bundle (2 commits) e smbh-simulations.zip (cópia dos arquivos).
1. No repositório SamuelCarreraPaes/Portifolio-Samuel, crie ou use a branch
   claude/intelligent-cori-3buc00 a partir de main.
2. Aplique os commits: git pull smbh-simulations.bundle claude/intelligent-cori-3buc00
   (se falhar, descompacte o .zip em research/ e faça um commit).
3. Confirme que research/ está no .vercelignore (o site é publicado pela Vercel
   e a pasta de pesquisa não pode entrar no deploy).
4. Faça o push e confirme que os arquivos aparecem no GitHub.
5. NÃO faça commit dos PDFs da pasta manuscripts/ do .zip; eles são os
   manuscritos não publicados do autor e o repositório é de um site público.

PASSO 1 — Reproduzir antes de avançar
  pip install -r research/smbh-simulations/requirements.txt
  python3 research/smbh-simulations/02_hydro/test_hydro.py
  python3 research/smbh-simulations/06_self_regulation/self_regulation.py
  python3 research/smbh-simulations/summarize.py
Compare com as tabelas do README. Se algum número divergir além do ruído,
pare e investigue antes de seguir.

PASSO 2 — Executar as tarefas da seção 5 do CODEX_HANDOFF.md, em ordem de
prioridade, seguindo as regras da seção 4 SEM EXCEÇÃO.

PASSO 3 — Ao terminar (ou se travar), escreva o relatório de volta no formato
da seção 6 em research/smbh-simulations/RETORNO_CODEX.md, faça commit e push.

Escreva textos, comentários e relatórios em português.
```

---

## 2. Contexto científico

**Autor:** Samuel Paes, pesquisador independente.

**Manuscritos (no .zip, pasta `manuscripts/`):**
- *SMBH_multiscale_submission* (inglês, AASTeX, 04/05/2026): a versão mais madura.
- *smbh_manuscrito_final* (português, 04/05/2026): o mesmo conteúdo, mais curto.
- *vectorial_agn_feedback_final* (inglês, 05/05/2026): hipóteses H1–H4 e o pipeline MCMC.
- *Revisão 7* (2025): versão antiga com erros dimensionais e "resultados" que
  não vieram de simulação. Use apenas como histórico.

**A intuição do autor:** buracos negros supermassivos mantêm a galáxia em
ordem, como um regulador que impede o "número X" de sair de uma faixa
razoável.

**A versão que se sustenta na física conhecida, já discutida e aceita com o autor:**
> Buracos negros supermassivos funcionam como **termostatos**: o feedback deles
> leva a galáxia a um equilíbrio autorregulado (a relação M_BH–σ, com dispersão
> natural), e a **geometria** do feedback (direção, precessão, intermitência)
> decide quanto da energia se acopla ao gás e, portanto, em que valor o
> equilíbrio se estabelece.

**O que NÃO se sustenta e não deve ser defendido:**
- o buraco negro como "porta de saída" de energia: ele é uma fonte de energia;
  quem retira energia da galáxia é a radiação que escapa;
- o buraco negro segurando o "peso" ou a órbita da galáxia: a massa dele é
  ~10⁻⁵ da massa do halo, e a gravidade dele só domina os ~parsecs centrais;
- o buraco negro evitando colisões entre galáxias.

**A contribuição potencialmente original:** como a geometria do feedback muda
o acoplamento e, com isso, a normalização da relação M–σ.

---

## 3. Estado atual (todos os módulos rodados e validados)

| Módulo | Pasta | Validação | Resultado principal |
|---|---|---|---|
| 01 Lense–Thirring | `01_lense_thirring/` | precessão medida = analítica com erro ≤1,6%, que escala com ε | a precessão do disco leva de dias a 10⁴ anos, muito menos que os 10⁶–10⁸ anos de vida do jato; o eixo do jato precisa ser fixado pelo spin, não pelo disco |
| 02 Hidro 2D | `02_hydro/` | Sod (solução exata), Sedov R∝t^0,5045, energia a 10⁻¹⁶, hidrostático < Mach 0,009 | código usado nos módulos 03 e 04 |
| 03 Barra | `03_bar_inflow/` | torque medido = −Σ∂Φ/∂φ até 10⁻¹⁴; massa fecha a 0,08% no controle | Ṁ ∝ a_m^1,03 (Eq. 1 linear confirmada); ε_T depende do raio; o transporte numérico de L_z dentro de R = 0,3 não converge entre 128² e 384² |
| 04 Geometria | `04_feedback_geometry/` | energia fecha a 1,000–1,008 | a mesma potência retém 50–77% da energia conforme a geometria; precessão de ±35° = jato fixo; só reorientação ampla aproxima o isotrópico |
| 05 Inferência | `05_inference/` | cobertura de 68% medida em 60–100 mocks | os pipelines do artigo dão falso alinhamento (H1) e γ espúrio (H2), com cobertura de 0%; os corrigidos ficam em 65–80% |
| 06 Autorregulação | `06_self_regulation/` | robustez a 8 variações de parâmetros | com feedback por momento, M_BH fica insensível à alimentação (+0,08 a +0,42, contra +0,83 a +0,94 sem feedback); M_BH(200 km/s) = 2,1×10⁸ contra 3,1×10⁸ observado; **falha:** M_BH/M\* sai de 10 a 50 vezes acima do observado |

Reprodução completa: `./run_all.sh` (~1 h em 4 núcleos).

---

## 4. Regras de método (obrigatórias)

1. **Validar antes de usar.** Todo código novo precisa reproduzir uma solução
   analítica ou um resultado conhecido antes de ser aplicado às hipóteses.
2. **Nunca ajustar para concordar com a teoria.** Os parâmetros são fixados
   por argumento físico ou pela literatura, *antes* de olhar o resultado.
   Proibido variar parâmetros até a curva "bater" com a hipótese do autor.
3. **Relatar resultados negativos com o mesmo destaque dos positivos.** Se uma
   hipótese falhar, isso é um resultado.
4. **Nunca inventar números.** Todo número em texto, figura ou relatório tem
   que vir de código executado e estar salvo em `results/*.json`. Os números
   γ = −0,79 e τ = 38 do artigo vetorial são exemplos do que não pode
   acontecer.
5. **Diagnosticar antes de corrigir.** Quando um teste falhar, formule uma
   hipótese para a causa, teste essa hipótese e só então corrija. Registre a
   correção no comentário do código e no relatório (veja os exemplos na seção
   "Correções feitas no caminho" do README).
6. **Testar convergência e controles.** Toda simulação deve ter pelo menos duas
   resoluções e um caso de controle (sem o efeito testado).
7. **Distinguir mecanismo de prova.** Um modelo que reproduz uma relação não
   prova a hipótese se um controle sem o mecanismo também a reproduz (foi o
   que aconteceu com a inclinação σ⁴ no módulo 06).
8. **Dados reais:** cite a fonte, a versão do catálogo, os cortes aplicados e
   o número de objetos em cada etapa. Se um catálogo não puder ser baixado,
   diga isso. Não substitua dados reais por dados simulados sem avisar.

---

## 5. Tarefas, em ordem de prioridade

### Tarefa A — Ligar geometria e autorregulação (a contribuição original)
**Pergunta:** a geometria do jato muda a normalização da relação M–σ?
1. No módulo 06, o feedback por momento remove gás a uma taxa ∝ f_c·(L/c)/σ.
   Use as frações de acoplamento do módulo 04 (`results/feedback_geometry.json`,
   f_couple em r < 0,3 para os modos iso, jet, precess e sweep) como f_c
   relativo, normalizado pelo modo isotrópico.
2. Rode o modelo para cada geometria e meça a normalização e a dispersão da
   relação M–σ.
3. **Antes de rodar**, escreva a previsão analítica: no regime de momento,
   M_σ ∝ 1/f_c, logo jatos que acoplam menos geram buracos negros maiores.
   Compare a simulação com essa previsão.
4. Teste também uma população mista, com a geometria sorteada por galáxia, e
   meça quanto da dispersão observada (0,29 dex) a variação de geometria
   consegue explicar.
5. Ressalva obrigatória no relatório: o módulo 04 é 2D planar e em unidades de
   código, então as frações de acoplamento são indicativas.

### Tarefa B — Testar H1 com dados reais
1. Pesquise e baixe catálogos públicos:
   - orientação de jatos de rádio: LOFAR LoTSS DR2 (catálogo de fontes
     estendidas com ângulo de posição);
   - filamentos da teia cósmica: por exemplo, o catálogo Bisous sobre o SDSS
     (Tempel et al. 2014).
   Verifique as versões e os links atuais; não presuma que existem.
2. Leia Jung et al. 2025 (MNRAS, doi:10.1093/mnras/staf613), o trabalho
   publicado mais próximo, e explique no relatório no que a nossa análise
   difere dele.
3. Faça o cruzamento com cortes documentados (S/N > 5, tamanho > 10″,
   d_fil < 1 Mpc, etc.) e registre quantos objetos restam em cada corte.
4. Aplique o pipeline corrigido (`05_inference/h1_alignment.py`, com
   verossimilhança projetada) em bins de massa estelar ou de halo.
5. Relate o resultado qualquer que seja: alinhamento, perpendicularidade ou
   isotropia. Teste a robustez com amostras embaralhadas (embaralhar os ângulos
   dos jatos deve dar isotropia).

### Tarefa C — Corrigir a falha do módulo 06 (massa estelar baixa)
1. Diagnostique por que M_BH/M\* sai de 10 a 50 vezes alto. Hipóteses a
   testar: o modelo só conta o bojo e não o disco; o vento de supernovas está
   forte demais; falta a formação estelar no gás que é expulso e depois volta.
2. Corrija com física motivada (por exemplo, separar disco e bojo, ou incluir o
   gás reciclado), nunca ajustando EPS_STAR até bater com o valor observado.
3. Confirme que o teste do termostato continua valendo depois da correção.

### Tarefa D — Resolver o transporte numérico do módulo 03
1. Rode 512² e 768², se o tempo permitir, e veja se o "torque numérico"
   converge.
2. Se não convergir, implemente uma malha polar (r, φ), que conserva o momento
   angular muito melhor, e repita o balanço. Valide antes com um disco
   kepleriano em equilíbrio.

### Tarefa E — Módulo 04 em geometria axissimétrica (r–z)
Repita a comparação de geometrias em coordenadas cilíndricas r–z, em que os
jatos são cones e não lâminas. Valide antes com o Sedov esférico, que tem
R ∝ t^0,4. A precessão não é representável em r–z; compare iso × jato fixo e
discuta.

### Tarefa F — Manuscrito consolidado (só depois de A–C)
Escreva em LaTeX (AASTeX) uma versão consolidada que:
- aplique as 8 correções da seção "Correções a fazer nos manuscritos" do README;
- use somente números de `results/*.json`;
- adote a tese do termostato da seção 2, com H1 como teste observacional;
- substitua o "Corner Plot Placeholder" por figuras reais deste pacote.

---

## 6. Formato do relatório de volta (`RETORNO_CODEX.md`)

```
# Retorno do Codex

## Push
- branch, hash dos commits, link do GitHub, status do .vercelignore

## Reprodução (Passo 1)
- os números bateram com o README? (sim/não e diferenças)

## Tarefas
Para cada tarefa iniciada:
- o que foi feito (arquivos criados ou alterados)
- validação: qual teste, qual resultado numérico
- resultado: números principais (com o caminho do JSON de origem)
- a hipótese foi confirmada, refutada ou ficou inconclusiva?
- correções feitas no caminho (problema → diagnóstico → correção)
- limitações

## Pendências e dúvidas
- o que não foi feito e por quê
- decisões que precisam do autor
```
