# D4 — convergence pilot and performance gate
Register before D4. D3 remains a distinct validation. D4 uses the same
polar flux and potential, contact+diode, but aligns radial sink r=.06
and diagnostic face r=.30 at every resolution. Goal: full interval
0–2.5 bar periods, diagnostic window 1.5–2.5, a_m=0 and .04.
Domain [.04,2], sound speed .08, identical initial profile, sink t=.05.
Use nr=98,196 and nphi=64,128 respectively as affordable first two
aligned grids; if feasible third 392x256. Exact radial geometry:
dr=.02 and .01, one and two sink cells, 13 and 26 cells inside
diagnostic face; use integer face indices and verify radius tolerances.
Convergence requires bar minus paired control, positive sink excess,
consistent net physical flux and torque sign and magnitude, change
<10% of fine relative paired excess for sink and outer mass influx,
no large floor contribution (relative <1e-5 of initial window mass),
closure <1e-9 and no boundary influx. Two resolutions can indicate
convergence but three preferable; do not compare unlike area.
A change in net torque sign or near-zero excess is not convergence.
Check signed angular momentum flux, boundary losses, mass stored and
sink separately; acknowledge inner boundary and density floor sensitivity.
If computational limit is reached, retain labeled partial results only.
No inference of astrophysical validation from one pair of grids.

Performance variant (before D4): remove per-face allocations in P.rhs
by scalar reconstruction with same arithmetic, preserve flux/limiting.
Test bitwise digest of RHS and short trajectory on deterministic
non-axisymmetric positive states at two sizes, with both boundary
types and shear variants. Preserve old run logs and record benchmark.
Regression D3 flux and disk after change. If regression fails,
restore original via base-commit file or saved local copy; no speedup
claim without measured times. No change to physical model.

Operational time budget: up to 240 s per run, checkpoint every .1
bar period, including exact 1.5 and 2.5. All variants share this
time clipping. Only full window is included in convergence test.
For each aligned pair, compute signed bar-minus-control excesses;
relative difference abs(coarse-fine)/abs(fine), require <0.10
for sink M, inward M, net torque and inward J; torque negative
in both resolutions is additionally required to interpret a loss
of angular momentum due to the bar. No division by zero; report
null if the fine excess vanishes. Report the sink plus inner
boundary outflow too (not a measured SMBH accretion rate).
The floor ledger is for the diagnostic region, not the full domain.
Checkpoint arrays are local, excluded from Git. Source hash/config
checked before resume. Reproduce D3 on optimized implementation
and compare results excluding runtime (bitwise regression fixture
already measures arithmetic equality).

## D4b — teste adicional de sensibilidade do centro
Registrado após o resultado 98x64 e antes do teste D4b. Hipótese:
se o excesso de transporte para r=.30 não implica excesso de sink,
a região interna (diodo e extensão efetiva do sumidouro) pode
influenciar a interpretação. Deslocar somente a fronteira interna
de .04 para .02 (dr=.02, 99x64, raio externo 2, sink .06, corte .30,
demais parâmetros idênticos, mesma partição temporal). O número de
células do sink passa de uma a duas: variação acoplada do domínio e
área do sumidouro, NÃO isolamento da condição de contorno. 
Executar par a_m=0/.04, janela tardia, com balanços e checagem de
ingresso iguais. Comparar diferença bar-controle de massa pelo
raio .30, sink M, massa total removida (sink+saída interna), torque,
J e acumulação. Se o sinal do excesso de sink ou remoção total
mudar, ou |diferença|/|baseline|>0,1, declarar dependência da
modelagem central. Não reinterpretar D4 como aprovação mesmo se
uma variante apresentar excesso positivo; não calibrar ao resultado.
