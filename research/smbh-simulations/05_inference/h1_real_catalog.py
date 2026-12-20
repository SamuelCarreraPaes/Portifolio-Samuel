"""Piloto observacional com catálogos reais; sem interpretar eixo de contorno como AGN confirmado."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.integrate import cumulative_trapezoid
from scipy.spatial import cKDTree
from scipy.stats import kstest
import h1_alignment as H

ROOT=Path(__file__).resolve().parent.parent
def read_tsv(p):
    d=pd.read_csv(p,sep='\t',comment='#',skip_blank_lines=True,dtype=str)
    return d.iloc[2:].reset_index(drop=True)

def basis(ra,dec):
    r,d=np.radians(ra),np.radians(dec)
    los=np.stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)],axis=-1)
    east=np.stack([-np.sin(r),np.cos(r),np.zeros_like(r)],axis=-1)
    north=np.stack([-np.sin(d)*np.cos(r),-np.sin(d)*np.sin(r),np.cos(d)],axis=-1)
    return los,east,north

def axial(a,b): return np.abs((a-b+np.pi/2)%np.pi-np.pi/2)

def main(radio,fil):
    a=read_tsv(radio); f=read_tsv(fil)
    assert len(f)==275599
    assert a.Source.str.strip().is_unique
    count={"radio_server_prefilter":len(a),"filament_points":len(f)}
    cols=[c for c in a if c!='Source']
    a[cols]=a[cols].apply(pd.to_numeric,errors='coerce')
    def cut(name,mask):
        nonlocal a
        a=a.loc[mask].copy(); count[name]=len(a)
    cut("sn_gt_5",(a.e_Ftot>0)&(a.Ftot/a.e_Ftot>5))
    cut("size_gt_10_confirm_redshift",(a.CompSize>10)&a.zspecSDSS.between(.009,.15)&(a.zwarnSDSS==0))
    cut("valid_optical_coordinates_and_PA",a[['RAOdeg','DEOdeg','CompPA','CompWidth']].notna().all(axis=1))
    cut("elongation_gt_1_5",(a.CompWidth>0)&(a.CompSize/a.CompWidth>1.5))
    cut("reliable_stellar_mass",(a.q_logMass==1)&a.logMass.notna())
    # Coordenadas SDSS (Tempel): x=-D sin lambda; y=D cos lambda cos eta;
    # z=D cos lambda sin eta. Rotação ortogonal para J2000.
    c,e,n=basis(185.,32.5); R=np.stack([-e,c,n],axis=0)
    assert np.allclose(R@R.T,np.eye(3))
    xyz=f[['x','y','z']].astype(float).to_numpy()@R
    v=f[['dx','dy','dz']].astype(float).to_numpy()@R
    los,east,north=basis(a.RAOdeg.to_numpy(),a.DEOdeg.to_numpy())
    zg=np.linspace(0,.16,5000); dg=cumulative_trapezoid(2997.92458/np.sqrt(.27*(1+zg)**3+.73),zg,initial=0)
    g=los*np.interp(a.zspecSDSS,zg,dg)[:,None]
    dist,idx=cKDTree(xyz).query(g)
    tangent=v[idx]
    pf=np.arctan2(np.sum(tangent*east,axis=1),np.sum(tangent*north,axis=1))
    projected=np.hypot(np.sum(tangent*east,axis=1),np.sum(tangent*north,axis=1))
    a['dist']=dist; a['filPA']=pf; a['projection']=projected
    cut("distance_lt_1_Mpc_h07",a.dist<.7)
    cut("projected_filament_non_degenerate",a.projection>.1)
    pa=np.radians(a.CompPA.to_numpy()); fp=a.filPA.to_numpy(); psi=axial(pa,fp)
    mass=a.logMass.to_numpy()
    assert np.allclose(axial(np.array([0.,np.pi/2,np.pi]),0),[0,np.pi/2,0])
    rng=np.random.default_rng(20261220)
    result={"counts":count,"catalogs":{"radio":"VizieR J/A+A/678/A151/catalog (Hardcastle 2023), prefilter zspecSDSS=0.009..0.15, zwarnSDSS=0, CompSize>10","filaments":"VizieR J/MNRAS/438/3465/table2 (Tempel 2014)"},"sha256":{str(Path(p).name):hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (radio,fil)},"cosmology":{"Omega_m":.27,"Omega_Lambda":.73,"h_for_distance_cut":.7},"method":"nearest sampled spine point; composite bounding-hull PA, not confirmed jet; exploratory","bins":{}}
    print(count,flush=True)
    # Tabela corrigida original, marginal sobre orientação aleatória de filamento.
    # Aplicação exploratória: seleção observacional pode alterar as inclinações.
    if len(a)>=10:
        table=H.build_table(rng,nsamp=200000)
        for label,sel in [('all',np.ones(len(a),bool)),('logM_lt_11',mass<11),('logM_ge_11',mass>=11)]:
            p=psi[sel]; pp=pa[sel]; ff=fp[sel]
            if len(p)<10:
                result["bins"][label]={"N":len(p),"status":"amostra insuficiente"}; continue
            k=H.KGRID; ll=np.array([np.sum(table(np.column_stack([np.full(len(p),x),p]))) for x in k])
            def fit(p):
                l=np.array([np.sum(table(np.column_stack([np.full(len(p),x),p]))) for x in k])
                return float(k[np.argmax(l)])
            stat=float(np.mean(np.cos(2*p)))
            perm=np.array([np.mean(np.cos(2*axial(rng.permutation(pp),ff))) for _ in range(1000)])
            # Embaralhamento preserva distribuição marginal dos PAs.
            keep=k[ll>=ll.max()-.5]
            result["bins"][label]={"N":len(p),"mean_cos2psi":stat,
                "mean_cospsi":float(np.mean(np.cos(p))),"ks_uniform_pvalue":float(kstest(p/(np.pi/2),'uniform').pvalue),
                "watson_kappa_grid_mle":float(k[np.argmax(ll)]),"kappa_profile_approx_68":[float(keep[0]),float(keep[-1])],
                "permutation_pvalue_two_sided_centered":float((1+np.sum(np.abs(perm-perm.mean())>=abs(stat-perm.mean())))/1001),
                "permutation_null_mean_cos2psi":float(perm.mean()),"permutation_null_sd":float(perm.std())}
    else: result["status"]="amostra insuficiente para inferência"
    (ROOT/'results/h1_real_catalog.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
if __name__=='__main__':main(*sys.argv[1:])
