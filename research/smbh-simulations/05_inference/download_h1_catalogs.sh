#!/usr/bin/env bash
# Dados públicos; usar espelho Harvard de VizieR. Não versionar os catálogos.
set -euo pipefail
dest="${1:?Informe diretório de destino fora do repositório}"
mkdir -p "$dest"
curl -fLsS --max-time 180 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/438/3465/table2&-out.max=unlimited&-out=ID,IDpt,x,y,z,dx,dy,dz' -o "$dest/filaments.tsv"
curl -fLsS --max-time 180 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A%2BA/678/A151/catalog&-out.max=unlimited&-out=Source,RAOdeg,DEOdeg,Ftot,e_Ftot,CompSize,CompWidth,CompPA,zspecSDSS,zwarnSDSS,logMass,q_logMass&zspecSDSS=0.009..0.15&zwarnSDSS=0&CompSize=%3E10' -o "$dest/radio.tsv"
