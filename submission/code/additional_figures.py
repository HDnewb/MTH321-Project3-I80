"""Plot numerical equivalents of the remaining report exhibits."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from fv import step
from replay import bins,panel
out=Path('outputs')
def save(fig,name):
    fig.savefig(out/(name+'.png'),dpi=170,bbox_inches='tight')
    plt.close(fig)

def main():
    for N,methods,name in [(400,['Godunov','MUSCL'],'fig02'),(100,['Rusanov','Godunov','MUSCL'],'fig04'),(100,['Rusanov','LW','LF','Godunov','MUSCL'],'fig05')]:
        fig,ax=plt.subplots(1,3 if name=='fig05' else 2,figsize=(12,3.7),layout='constrained')
        x=(np.arange(N)+.5)/N
        if name=='fig05':
            r=.3+.1*np.sinc(1/N)*np.sin(2*np.pi*x)
            nodes, weights = np.polynomial.legendre.leggauss(8)
            points = x[:, None] + nodes/(2*N)
            xi = points.copy()
            for _ in range(24):
                xi = points - .15*(.4-.2*np.sin(2*np.pi*xi))
            means = (.3+.1*np.sin(2*np.pi*xi)) @ weights / 2
            ax[0].plot(x,means,'k--',label='Exact cell means')
            for m in methods:
                v=r.copy()
                for _ in range(150): v=step(v,m,.1)[0]
                ax[0].plot(x,v,label=m)
            ax[0].set_title('Smooth wave')
        for j,(l,r) in enumerate([(.15,.65),(.8,.2)]):
            a=ax[-2+j]
            ref=np.where(x<.524,l,r) if j==0 else np.clip(.5-(x-.5)/.24,.2,.8)
            a.plot(x,ref,'k--',label='Exact (centres)')
            for m in methods:
                u=np.where(x<.5,l,r)
                remaining=.12*N
                while remaining>1.e-11:
                    c=min(remaining,.45)
                    u=step(u,m,c,bc=(l,r))[0]
                    remaining-=c
                a.plot(x,u,label=m)
            a.set(xlim=(.36,.66),title=['Shock','Rarefaction'][j])
        for a in ax:a.set(xlabel='Position',ylabel='Density')
        ax[-1].legend(fontsize=8)
        save(fig,name)
    b=pd.read_csv(out/'benchmarks.csv').query('test=="unforced" & N!=100')
    fig,ax=plt.subplots(figsize=(6,4))
    for m in ('Rusanov','Godunov','MUSCL','WENO5'):
        p=b[b.method==m]
        ax.loglog(p.N,p.L1,'o-',label=m)
    ax.set(xlabel='Number of cells',ylabel='Mean absolute error')
    ax.legend()
    save(fig,'fig06')
    z=pd.read_csv('i80.csv')
    z['x']=z.local_y//50
    z['j']=(z.global_time-1113433200000)//10000
    slopes=pd.read_csv(out/'slopes.csv')
    fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    for l,s in [(6,10),(6,20),(6,30),(7,30)]:
        x,y=bins(panel(z,l),s,25)
        lab=f'{l} lanes, {s} veh-s'
        ax[0].plot(x,y,'o-',ms=3,label=lab)
        p=slopes[(slopes.lanes==l)&(slopes.support==s)]
        ax[1].plot(p.cutoff,p.mph,'o-',label=lab)
    ax[0].set(xlabel='Density (veh/mi)',ylabel='Median flow (veh/h)')
    ax[1].set(xlabel='Lower bound (veh/mi)',ylabel='Slope (mph)')
    ax[0].legend(fontsize=8)
    save(fig,'fig09')
    r=pd.read_csv(out/'lags.csv')
    fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    for i,a in enumerate(ax):
        for s in (10,20,30):
            t=r[(r.differenced==i)&(r.support==s)]
            a.plot(t.start_ft,t.lag_s,'o-',label=f'{s} veh-s')
        a.set(title=['Raw density','First differences'][i],xlabel='Upstream cell start (ft)',ylabel='Best lag (s)',ylim=(-110,110))
        a.legend()
    save(fig,'fig10')
    p=pd.read_csv(out/'pooled.csv')
    fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    models=['Persistence','LF','Rusanov','Godunov','MUSCL']
    for m in models:
        b=p.groupby('horizon')[m]
        ax[0].plot([10,30,60],b.median(),'o-',label=m)
        ax[0].fill_between([10,30,60],b.min(),b.max(),alpha=.13)
    ax[0].set(xlabel='Horizon (s)',ylabel='MAE (veh/mi)')
    ax[0].legend(fontsize=8)
    v=p.query('horizon==60').copy()
    v['skill']=1-v.MUSCL/v.Persistence
    a=v.pivot(index='support',columns='width',values='skill')
    ax[1].imshow(a,cmap='RdBu',vmin=-.11,vmax=.11)
    for i in range(3):
        for j in range(3):
            ax[1].text(j,i,f'{a.iloc[i,j]:.3f}',ha='center',va='center',color='white' if a.iloc[i,j]>.06 else 'black')
    ax[1].set(xticks=range(3),xticklabels=a.columns,yticks=range(3),yticklabels=a.index,xlabel='Bin width (veh/mi)',ylabel='Support (veh-s)',title='MUSCL skill at 60 s')
    save(fig,'fig11')
    y=pd.read_csv(out/'profiles.csv')
    e=pd.read_csv(out/'cells.csv.gz').query('support==20 & width==25')
    fig,ax=plt.subplots(2,3,figsize=(13,6),layout='constrained')
    x=(np.arange(35)+.5)*50
    for j,h in enumerate([10,30,60]):
        u=e.query('issue==720 and horizon==@h and method=="LF"').set_index('cell').observed.reindex(range(35)).to_numpy()
        ax[0,j].plot(x,u,'k--',label='Observed')
        for m in models:
            v=y.query('issue==720 and horizon==@h and method==@m').iloc[0,4:].to_numpy(dtype=float)
            ax[0,j].plot(x,v,label=m)
            ax[1,j].plot(x,v-u)
        ax[0,j].set(title=f'{h} s',ylabel='Density (veh/mi)')
        ax[1,j].set(xlabel='Position (ft)',ylabel='Signed error (veh/mi)')
    ax[0,2].legend(fontsize=7)
    save(fig,'fig12')
    fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    for m in models:
        u=y.query('method==@m & horizon==60')
        ax[0].plot(u.issue,u.TV,'o-',label=m)
        t=e.query('method==@m & horizon==60').groupby('issue').error.mean()
        ax[1].plot(t.index,t,'o-',label=m)
    ax[0].set(xlabel='Issue time (s)',ylabel='Total variation (veh/mi)')
    ax[1].set(xlabel='Issue time (s)',ylabel='MAE (veh/mi)')
    ax[0].legend(fontsize=8)
    save(fig,'fig13')
if __name__=='__main__':main()
