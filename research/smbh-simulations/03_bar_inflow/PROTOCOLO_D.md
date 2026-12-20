# Fase D — diagnóstico discreto e convergência

Previsão: se o erro dominante for a estimativa pelo anel, usar diretamente
fluxos numéricos de cada face deve fechar o balanço de massa e reduzir o
resíduo aparente de J. Se os fluxos cruzados de momento linear não forem
simétricos na malha cartesiana, existirá um termo discreto de torque mesmo
com o balanço exato fechado. Não confundir fechamento algébrico com
conservação física.

Para uma região de células com máscara m, define-se F_J nas faces usando
o braço de alavanca da face. Somando as contribuições do momento linear
ao J centrado nas células, em x resulta um termo adicional
dx*dy*F_x(rho v)*(m_L+m_R)/2; em y, o termo é
-dx*dy*F_y(rho u)*(m_B+m_T)/2. A diferença é o torque discreto
D. A identidade dJ/dt = T_grav - F_J + D - J_sink é exata para os
fluxos de cada estágio, com correção explícita dos pisos de densidade
no orçamento de massa. Integração SSP-RK2 pelos pesos corretos. Não
modificar a dinâmica original. Usar máscara R<0,3, janela original
1,5–2,5 períodos da barra, amplitude 0,04 e controle sem barra. Comparar
anel de largura fixa 0,06 com fluxo exato. Reportar torque discreto e
erro do anel separadamente. Para controle sem barra, nunca dividir
pelo torque gravitacional nulo; normalizar pelo J inicial na janela.
Testar: identidade com fluxos artificiais, avanço opt-in idêntico ao
legado e fechamento relativo <1e-9. Só declarar convergência física se
|D|/|T_grav| <0,1 nas duas malhas finas e variação de fluxo/acréscimo
<10% entre elas; limiar exploratório previamente fixado. O domínio,
potencial e sumidouro são os originais. Executar 128/256/384/512 conforme
custo; 768 é condicional ao tempo. Rodadas parciais não substituem
a janela completa. Referência metodológica: Byerly et al. 2014,
https://arxiv.org/abs/1404.5942 (esquema híbrido conservativo; não
alegamos tê-lo reproduzido).
