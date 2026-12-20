"""Chronological experiment. No network needed. All reported times here are seconds."""
from pathlib import Path
import numpy as np
import pandas as pd
from fv import step
from hashlib import sha256
out=Path('outputs')
out.mkdir(exist_ok=True)
raw=Path("i80.csv")
methods=['Persistence','LF','Rusanov','Godunov','MUSCL','LW','Upwind','WENO5']

def panel(z,lanes=6):
    a=z[(z.lane_id.between(1,lanes)) & (z.x.between(0,34))].groupby(['j','x']).v_vel.agg(['size','sum']).reset_index()
    a['k']=a['size']*10.56
    a['q']=a['sum']*7.2
    return a

def bins(a,support,width):
    r=a[a['size']>=support]
    b=r.groupby(r.k//width).q.agg(['median','size'])
    b=b[b['size']>=5]
    return (b.index.to_numpy()+.5)*width,b['median'].to_numpy()

def fit(a,s,w):
    x,y=bins(a[a.j<60],s,w)
    A,B=np.linalg.lstsq(np.column_stack((x,-x*x)),y,rcond=None)[0]
    assert A>0 and B>0
    return A,A/B

def initial(obs,i):
    y=obs[i-1]
    finite=np.isfinite(y)
    return np.interp(np.arange(35),np.where(finite)[0],y[finite])

def forecast(v0,m,vf,jam,sub=1):
    # 50-ft observations, mph, seconds. Land at both ends of each target window.
    u=np.repeat(v0,sub)/jam
    bc=u[0],u[-1]
    speed=1-2*u.mean()
    tau=3600*50/(5280*sub*vf)
    result={}
    retries=0
    for j in (1,3,6):
        u=np.repeat(v0,sub)/jam
        t0=0
        while t0<10*(j-1)-1e-10:
            dt=min(.4*tau,10*(j-1)-t0)
            u,n=step(u,m,dt/tau,bc,speed) if m!='Persistence' else (u,0)
            retries+=n
            t0+=dt
        avg=np.zeros_like(u)
        t=0
        while t<10-1e-10:
            dt=min(.4*tau,10-t)
            v,n=step(u,m,dt/tau,bc,speed) if m!='Persistence' else (u,0)
            assert v.min()>=-1.e-10 and v.max()<=1+1.e-10,(m,v.min(),v.max())
            retries+=n
            avg+=dt*(v+u)/20
            t+=dt
            u=v
        if j in [1,3,6]: result[j]=avg.reshape(35,sub).mean(axis=1)*jam
    return result,retries

def main():
    assert sha256(raw.read_bytes()).hexdigest()=="b8de1abaedee553256f55aac7abdaabb79b69f09a638700469ec7c7fbd851fc0"
    z=pd.read_csv(raw)
    z['t']=((z.global_time-1113433200000)//1000).astype(int)
    z['x']=(z.local_y//50).astype(int)
    z['j']=z.t//10
    assert z.t.between(0,899).all() and len(z)==122661
    print('Data SHA256',sha256(raw.read_bytes()).hexdigest())
    a=panel(z)
    assert len(a)==3006 and (a['size']>=30).sum()==2633
    a.to_csv(out/'panel.csv',index=False)
    b=z.sort_values(['vehicle_id','t'])
    g=b.groupby('vehicle_id')
    merges=b[(g.lane_id.shift()==7)&b.lane_id.between(1,6)&(g.t.diff()==1)]
    print('Ramp transitions',merges.groupby(merges.t//300).size().to_dict())
    slope=[]
    for lane,p in [(6,a),(7,panel(z,7))]:
        for s in [10,20,30]:
            x,y=bins(p,s,25)
            for lower in (300,350,400,425,450,475):
                k,f=x[x>=lower],y[x>=lower]
                beta=np.polyfit(k,f,1)[0]
                slope.append([lane,s,lower,beta,beta*5280/3600,np.corrcoef(k,f)[0,1]**2,x[y.argmax()],y.max()])
    pd.DataFrame(slope,columns='lanes support cutoff mph ft_s r2 peak_k peak_q'.split()).to_csv(out/'slopes.csv',index=False)
    assert abs(slope[15][3]+9.4803)<.0001
    def grid(s):
        return a[a['size']>=s].pivot(index='j',columns='x',values='k').reindex(index=range(90),columns=range(35)).to_numpy()
    obs=grid(10)
    errors=[]
    profile=[]
    refinement=[]
    stress=a.copy()
    stress.loc[stress.j>=60,['k','q']]=1e10
    for s in (10,20,30):
        for w in (20,25,40):
            vf,jam=fit(a,s,w)
            assert fit(stress,s,w)==(vf,jam)
            for i in (60,66,72,78,84):
                v0=initial(obs,i)
                corrupt=obs.copy()
                corrupt[i:]=1e10
                assert np.array_equal(v0,initial(corrupt,i))
                for m in methods:
                    pred,retries=forecast(v0,m,vf,jam)
                    for j,y in pred.items():
                        target=obs[i+j-1]
                        if (s,w)==(20,25):
                            profile.append([i*10,j*10,m,np.abs(np.diff(y)).sum(),*y])
                        for k in np.flatnonzero(np.isfinite(target)):
                            errors.append([s,w,vf,jam,i*10,m,j*10,k,target[k],y[k],abs(y[k]-target[k]),retries])
                    if (s,w,m)==(20,25,'MUSCL'):
                        for r in (1,2,4):
                            y=forecast(v0,m,vf,jam,r)[0][6]
                            refinement.append([i*10,r,np.nanmean(abs(y-obs[i+5])),np.mean(abs(y-pred[6]))])
    pd.DataFrame(profile,columns=['issue','horizon','method','TV']+list(range(35))).to_csv(out/'profiles.csv',index=False)
    df=pd.DataFrame(errors,columns='support width vf jam issue method horizon cell observed predicted error retries'.split())
    df.to_csv(out/'cells.csv.gz',index=False)
    k=['support','width','horizon','method']
    pooled=df.groupby(k).error.mean().unstack()
    print(pooled.loc[20,25].round(3).to_string())
    print(pooled.idxmin(axis=1).groupby(level=2).value_counts())
    print((1-pooled.div(pooled.Persistence,axis=0)).groupby(level=2).agg(['min','max']).round(3).to_string())
    pooled.to_csv(out/'pooled.csv')
    issues=df.groupby(k+['issue']).error.agg(['size','mean'])
    assert len(issues)==1080
    issues.to_csv(out/'issues.csv')
    print('Max retries',df.retries.max())
    rr=pd.DataFrame(refinement,columns=['issue','subcells','mae','change'])
    rr.to_csv(out/'subcells.csv',index=False)
    print(rr.groupby('subcells').mean())
    print('Cutoff tests passed.')
if __name__=='__main__': main()
