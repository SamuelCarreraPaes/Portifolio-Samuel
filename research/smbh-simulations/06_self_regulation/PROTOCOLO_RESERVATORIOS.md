# C2 — reservatórios explícitos: protocolo anterior à execução

Objetivo: separar a ejeção do bojo de escape do halo e verificar se uma
fonte adicional de gás para o disco melhora somente a massa total ou também
a relação física BH–bojo. O diagnóstico C anterior encontrou perda AGN
dominante. Não alterar os parâmetros estelares para ajustar observações.

## Arquitetura e hipóteses
- Manter a alimentação, formação estelar, sementes e relação halo–sigma do
  modelo anterior. Gás frio do bojo, gás frio do disco, estrelas de cada
  componente, CGM (com origem etiquetada), material perdido e massa equivalente
  irradiada são contabilizados separadamente. Não converter disco em bojo.
- O vento por momento satisfaz taxa de saída = acoplamento L/(c v_launch).
  Seguindo a motivação de King (2003), não se assume que o vento esvazia
  o halo. Para um potencial de esfera isotérmica truncada com
  v_c = sqrt(2) sigma, usa-se v_esc(r)=2 sigma sqrt[1+ln(R200/r)].
  R200 é estimado pela massa de halo e densidade crítica a H0=70.
  A velocidade de lançamento é uma parametrização, não uma previsão
  hidrodinâmica; a consistência entre massa de halo e potencial SIS é
  aproximada. Ejetados abaixo do escape voltam via CGM, com tempo de
  reincorporação t200=1/(10 H0); acima do escape ficam na conta de perda.
  O retorno exponencial é uma hipótese de sub-grade, não uma solução orbital.
- A circulação de gás pode alimentar tanto estrelas quanto BH; não se prevê
  antecipadamente que a razão BH/bojo diminua. A comparação principal é
  massa de estrelas do bojo, nunca massa do disco somada.
- Cenários fixados antes da execução: (1) legado, (2) legado sem AGN,
  (3) fonte ligada sigma e retorno 1 t200, (4) retorno mais rápido 0,1 t200,
  (5) mais lento 3 t200, (6) velocidade 3 sigma, (7) 6 sigma, (8) cenário
  3 com disco independente (mesma parcela de entrada do bojo, hipótese
  ilustrativa), (9) sem AGN com SN ligado e disco independente.
  SN no modelo com circulação retorna como aproximação de vento ligado;
  o controle legado mantém a perda original. Um controle adicional
  sem retorno AGN, mas com SN ligado, identifica o efeito incremental.
- Disco: parcela de entrada igual à do bojo somente no teste ilustrativo;
  raio = lambda R200/sqrt(2), lambda=0,04; v_c=sqrt(2)*sigma. A parametrização
  é inspirada no modelo de Mo, Mao & White (1998), sem supor que descreva
  populações de bojos clássicos. Não há transporte disco-bojo.
- População e sementes iguais ao diagnóstico anterior (300 galáxias) e
  dois passos temporais 200 mil e 100 mil anos. Ruído comum entre cenários
  no mesmo passo; ruídos entre passos não são trajetórias casadas.
- Critérios de auditoria: balanço relativo de massa <1e-10; não negatividade;
  equivalência com legado a tolerância relativa 1e-10. Verificar que
  normalização M200 e dispersão e viés de BH/bojo são estáveis (<0,1 dex)
  entre passos. Sem calibrar intensidades, declarar sucesso físico apenas
  se a mediana do resíduo BH/bojo em dex estiver a <=0,29 dex do ajuste
  Kormendy & Ho (2013), a normalização M200 a <=0,29 dex da relação M–sigma,
  e dlogMBH/dlogepsBH <=0,5 do controle sem AGN respeitando a mesma
  arquitetura. Estes são critérios exploratórios e não um teste de
  equivalência estatística observacional. A comparação KH13 vale para
  bojos clássicos/elípticas; o modelo não classifica morfologia.
- Referências: King 2003 https://doi.org/10.1086/379143 ; Kormendy & Ho
  2013 https://arxiv.org/abs/1304.7762 (Eq. 11, razão 0,49% a 10^11 Msol);
  Mo, Mao & White 1998 https://arxiv.org/abs/astro-ph/9707093 ;
  Zubovas et al. 2013 https://arxiv.org/abs/1302.0999 (motivação
  qualitativa de fontes galácticas, não calibração do modelo).
