"""Independent checks, smooth refinement and shock tests."""
from pathlib import Path
import numpy as np
import pandas as pd
from fv import q,step,face_flux
from time import perf_counter
out=Path("outputs")
out.mkdir(exist_ok=True)
def exact(N,t):
    return .5+.1*np.sinc(1/N)*np.sin(2*np.pi*((np.arange(N)+.5)/N-.3*t))

def smooth(N,m,cap=.45):
    u=exact(N,0)
    time=0
    steps=0
    while time<.1-1.e-13:
        dt=min(.45/N,cap,.1-time)
        def src(k):
            t=2*np.pi*((np.arange(N)+.5)/N-.3*(time+k*dt))
            return dt*(-.3-.2*np.sin(t))*.2*np.pi*np.cos(t)
        u,_=step(u,m,N*dt,src=src)
        time+=dt
        steps+=1
    return u,steps

def parabola(N,m):
    # Analytic inversion before crossing, eight Gauss points per cell.
    nodes,w=np.polynomial.legendre.leggauss(8)
    x=(np.arange(N)[:,None]+.5+.5*nodes)/N
    f=lambda z:.3+.1*np.sin(2*np.pi*z)
    z=x.copy()
    for _ in range(10):
        z-=(z+.15*(1-2*f(z))-x)/(1-.06*np.pi*np.cos(2*np.pi*z))
    u=f(x)@w/2
    exactmean=f(z)@w/2
    for _ in range(round(N*1.5)):
        u,n=step(u,m,.1)
        assert n==0
    assert abs(np.mean(u)-.3)<1e-12
    return abs(u-exactmean).mean()

def main():
    methods=['Rusanov','Godunov','MUSCL']
    rows=[]
    for m in methods:
        for n in (40,80,100,160,320):
            u,k=smooth(n,m,.00005)
            rows.append(('space',m,n,.00005,k,abs(u-exact(n,.1)).mean(),None))
        ref=smooth(64,m,.0000125)[0]
        for dt in [.002,.001,.0005,.00025]:
            u,k=smooth(64,m,dt)
            rows.append(('time',m,64,dt,k,abs(u-ref).mean(),None))
        for n in (40,80,160,320,640,1280,2560):
            times=[]
            for _ in range(3):
                start=perf_counter()
                u,k=smooth(n,m)
                times.append(perf_counter()-start)
            rows.append(('target',m,n,.45/n,k,abs(u-exact(n,.1)).mean(),np.median(times)))
    for m in methods+['LW','LF','WENO5']:
        for n in (40,80,100,160,320):
            rows.append(('unforced',m,n,.1/n,round(1.5*n),parabola(n,m),None))
    df=pd.DataFrame(rows,columns='test method N step_cap steps L1 seconds'.split())
    df.to_csv(out/'benchmarks.csv',index=False)
    print(df[(df.test=='target')&(df.L1<=5e-5)].groupby('method').first())
    v=np.zeros(200)
    v[80:120]=1
    retries=0
    for _ in range(100):
        v,n=step(v,'WENO5',.3)
        retries+=n
    print('Pulse retries, minimum, maximum, mass drift',retries,v.min(),v.max(),abs(v.mean()-.2))
    assert retries==75 and abs(v.mean()-.2)<1e-12
    for c in [.9,1.1]:
        v=(-1.)**np.arange(100)
        for _ in range(14):
            v-=c*(v-np.roll(v,1))
        print('Alternating mode',c,abs(v[0]))
        assert np.isclose(abs(v[0]),abs(1-2*c)**14)
    x=np.sin(2*np.pi*(np.arange(100)+.5)/100)
    for rho in [.3,.7]:
        up=step(x,'Upwind',.45,a=1-2*rho)[0]
        for eps in (.01,.001):
            print('Linearisation',rho,eps,max(abs((step(rho+eps*x,'Godunov',.45)[0]-rho)/eps-up)))
    for m in methods+['LW','LF','WENO5','Upwind']:
        for n in (35,70,140):
            u=np.full(n,.6)
            assert np.allclose(step(u,m,.4,(.6,.6),-.2)[0],u)
        f=lambda v:step(v,m,.4,a=.4)[0]
        u=.3+.1*x
        assert np.allclose(f(np.roll(u,7)),np.roll(f(u),7))
        assert np.isclose(np.mean(f(u)),.3)
    for a,b in [(.15,.65),(.8,.2)]:
        u=np.repeat([a,b],200)
        expected=.1275 if a<b else .25
        assert np.isclose(face_flux(u,'Godunov',.45,(a,b))[200],expected)
        for m in ('Godunov','MUSCL'):
            z=u.copy()
            for n in range(107):
                z=step(z,m,min(.45,48-.45*n),(a,b))[0]
            assert np.isclose(abs(np.diff(z)).sum(),abs(a-b))
    u=np.full(100,.2)
    source=np.zeros(100)
    source[50]=.001
    for _ in range(10):
        u=step(u,'Godunov',.4,src=lambda k:source)[0]
    assert np.isclose(u.mean()-.2,.0001)
    print('Periodic translation, constant states, Riemann fluxes, TV and storage passed.')
if __name__=='__main__': main()
