# Tarefa B — piloto observacional

Fontes recuperadas em 20/12/2026:
- Hardcastle et al. 2023, A&A 678 A151, VizieR
  [J/A+A/678/A151/catalog](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J%2FA%2BA%2F678%2FA151).
  A página do levantamento também lista a versão 1.2 com DESI DR1;
  o piloto usa a tabela publicada de 2023, não declara ter usado o FITS v1.2.
- Tempel et al. 2014, MNRAS 438, 3465, DOI 10.1093/mnras/stt2454,
  VizieR [J/MNRAS/438/3465/table2](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J%2FMNRAS%2F438%2F3465%2Ftable2).
- Transformação de coordenadas: [Orientation of galaxy spins relative to filaments of the large-scale structure of the Universe](https://www.cambridge.org/core/journals/publications-of-the-astronomical-society-of-australia/article/orientation-of-galaxy-spins-relative-to-filaments-of-the-largescale-structure-of-the-universe/8118ECEB79304D138399FADAF40BED06), equações 1–10 (referência também acessível na página Cambridge).
- Jung et al. 2025, [DOI 10.1093/mnras/staf613](https://doi.org/10.1093/mnras/staf613).
  Estuda relação entre orientação de galáxias ópticas, estruturas rádio e
  ambiente filamentar. Reporta maior aleatoriedade relativa jato–galáxia
  perto de filamentos. Nosso piloto tenta testar diretamente a orientação
  projetada rádio–filamento em cortes de massa e proximidade, com
  verossimilhança Watson projetada e permutação. Não equivale a replicar
  a seleção morfológica/jatos de Jung. O preprint integral foi posteriormente
  baixado de https://arxiv.org/pdf/2502.03730 e foram inspecionadas as seções
  de dados, método, discussão e conclusão. Jung utiliza DisPerSE de Malavasi
  et al. (2020) sobre SDSS DR12 LOWZ+CMASS, seleciona galáxias de massa
  estelar acima de 10^11 massas solares e estruturas rádio brilhantes, e
  aplica transporte paralelo aos ângulos quando necessário. Nosso cruzamento
  usa Bisous SDSS DR8, corte mais estrito de distância, e não aplica esse
  transporte pois projeta a tangente diretamente na posição da fonte.

O download de FITS v1.2 foi evitado (arquivo ~3,9 GB); os dois TSV reais e
completos segundo as consultas foram obtidos pelo espelho Harvard. O
espelho principal CDS retornou 404 nas tentativas deste ambiente.
A consulta rádio já aplica três cortes no servidor, portanto não se conhece
a contagem intermediária de cada um. As coordenadas e o PA vêm de contrapartida
óptica e maior eixo do contorno composto; não há confirmação individual
de AGN ou de jato. O corte de 1 Mpc usa h=0,7 explicitamente; a distância
é até um ponto tabulado da espinha, não até segmento interpolado.
A verossimilhança originalmente validada assume orientações isotrópicas
dos filamentos e erro de PA de 10 graus; o catálogo piloto não verifica
esses pressupostos. Não usar os valores de kappa como estimativa definitiva.

Reproduzir:
  bash 05_inference/download_h1_catalogs.sh /tmp/smbh-data
  python 05_inference/h1_real_catalog.py /tmp/smbh-data/radio.tsv /tmp/smbh-data/filaments.tsv

Hash dos dados, cortes, contagens e estatísticas em results/h1_real_catalog.json.
