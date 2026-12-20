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
