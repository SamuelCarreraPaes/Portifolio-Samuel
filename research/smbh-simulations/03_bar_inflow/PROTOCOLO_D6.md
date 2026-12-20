# D6 — defasagem temporal da entrada de gás e da remoção central
Pré-registro antes de reexecutar as trajetórias. Base
1747190ba7bee5e8bf1e494eb4379c167788e365. Modelo D5
inalterado; reexecutar as mesmas condições e partição temporal
de .1 período. Guardar orçamento exato de cada intervalo em
vez de somente duas janelas integradas. 98x64 alpha=0,.1,1
com/sem barra; 196x128 alpha=1 com/sem barra, 5 períodos.
Limite de 300 s por cenário, parcial identificada. Conferir
campos de orçamento D5 em 1.5–2.5 e 4–5 quando completos,
e identidade exata de estado final vs checkpoint local D5.
Conservação M/J <1e-9, ingresso no limite interno nulo.
Unidades de código/períodos, NÃO atraso observado.

## Hipóteses e métricas
H0: não há atraso positivo estável e preditivo entre excesso
de fluxo entrando em r=.30 e excesso de remoção central.
H1: entrada precede resposta de remoção com uma defasagem
positiva, mensurável e relativamente estável à resolução.
Usar diferenças bar-controle para remover contribuição de
captura sem barra, não correlacionar simplesmente dois
sinais crescentes. x=-Delta_FaceM / dt, y=Delta_sinkM/dt
e secundário y=(Delta_sinkM+Delta_innerM)/dt. A entrada é
fluxo líquido assinado, não uma população etiquetada de
partículas; não confundir pico de correlação com trânsito
individual. A massa acumulada central M(<.30) é estado
reservatório; balanço M para cada período deve fechar.

Teste primário: lags discretos -1..+1 período, 0.1 de
incremento, x(t-lag) vs y(t). Usar MESMO conjunto de
índices de resposta (10..39, série 50 intervalos), para
evitar viés por tamanho. Positivo = x antecede y.
Pearson em níveis e primeiras diferenças, sem p-valor
de dados independentes (autocorrelação temporal e modelo
não estacionário). Para diferenças manter alvo 11..39.
Picos na borda não identificam um ponto ótimo.
Teste preditivo: lags 0..1.5, selecionar usando apenas
treino t=1.55..3.45 (20 amostras) por MSE de regressão
linear intercepto+entrada, testar sem reajuste em
t=3.55..4.95 (15 amostras). Comparadores: entrada sem
atraso, persistência y de um intervalo anterior, modelo
de estado com massa central de excesso no início do
intervalo. Persistência é previsão 1 passo, não 1.5
períodos. Não interpretar ajuste como modelo causal.
Gates de evidência para alpha=1 em AMBAS as malhas:
pico positivo em níveis e diferenças, não borda,
picos dentro .2 período entre malhas; atraso escolhido
no treino >0, diferença <=.2 entre resoluções, RMSE
teste pelo menos 10% melhor que zero-lag e persistência;
verificar mesmo sinal no secundário remoção total.
Se falhar, registrar como inconclusivo, não escolher
outro lag depois. Alpha=.1 é somente exploratório
sem malha fina, e t_nu em r=.17 é ~34 períodos para
alpha=.1 (domínio temporal curto). Não prometer causa,
não deslocar dados para "corrigir" resultado. D6 é
independente do bloqueio E2.

Controle da análise: antes de examinar correlações D6, validar
o estimador com ruído branco determinístico deslocado 4
intervalos e com sinal invertido no sentido do atraso (lead).
