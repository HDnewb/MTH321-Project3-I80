import numpy as np, pandas as pd
from pathlib import Path
out=Path('outputs')
def main():
    df=pd.read_csv(out/'cells.csv.gz')
    rep=df.query('width==25 & support==20')
    def compare(d):
        return d.groupby(['horizon','method']).error.mean().unstack()
    base=compare(rep)
    print(base.round(2))
    paired=rep.query('horizon==60').groupby(['issue','method']).error.mean().unstack()
    print(paired.round(2))
    byissue=rep.groupby(['issue','horizon','method']).error.mean().unstack()
    print('counts',rep.query('method=="LF"').groupby('horizon').size())
    print('wins by issue',byissue.idxmin(axis=1).unstack())
    loo=pd.concat({i:compare(rep[rep.issue!=i]) for i in sorted(rep.issue.unique())},names=['omitted'])
    loo['winner']=loo.idxmin(axis=1)
    loo['Rusanov_minus_upwind']=loo.Rusanov-loo.Upwind
    print(loo[['winner','Rusanov_minus_upwind']])
    loo.to_csv(out/'omit_one.csv')
    err=rep.assign(square=rep.error**2)
    rms=err.groupby(['horizon','method']).square.mean().pow(.5).unstack()
    rms.to_csv(out/'rms.csv')
    print(rms.round(2))
    obs=rep.query('observed>=500')
    high=compare(obs)
    high.to_csv(out/'high.csv')
    print(high.round(2))
    print('High support counts',obs.query('method=="LF"').groupby('horizon').size())
    assert np.allclose(base.min(axis=1),[43.36,60.97,81.05],atol=.005)
    assert (df.groupby(['issue','horizon','cell']).size()==72).all()

    from replay import bins
    a=pd.read_csv(out/'panel.csv')
    lags=[]
    for s in (10,20,30):
        y=a[a['size']>=s].pivot(index='j',columns='x',values='k').reindex(index=range(90),columns=range(35))
        for i in (10,14,16,20):
            for diff,t in enumerate((y,y.diff())):
                r=[t[i].corr(t[i+10].shift(j)) for j in range(-10,11)]
                lags.append([s,i*50,(i+10)*50,diff,(np.argmax(r)-10)*10,max(r)])
        sm=y.T.rolling(3,center=True).mean().T.values[:,4:31]
        counts=(((sm[:,1:]-500)*(sm[:,:-1]-500))<0).sum(1)
        print('Crossings (support, none, one, several)',s,(counts==0).sum(),(counts==1).sum(),(counts>1).sum())
        assert (counts==1).sum()==9
    pd.DataFrame(lags,columns='support start_ft end_ft differenced lag_s correlation'.split()).to_csv(out/'lags.csv',index=False)
    for j in (0,30,60):
        x,y=bins(a[a.j.between(j,j+29)],30,25)
        print('Five-minute peak',j,x[np.argmax(y)])
    x,y=bins(a,10,25)
    A,B=np.linalg.lstsq(np.column_stack((x,-x*x)),y,rcond=None)[0]
    print('Global fit',A,A/B)
    rng=np.random.default_rng(321)
    idx=rng.integers(0,5,(2000,5))
    for m in ('Rusanov','MUSCL'):
        gain=(paired.Persistence-paired[m]).values
        print('Paired central range',m,np.percentile(gain[idx].mean(1),[2.5,97.5]))
    # Resample complete one-minute blocks, retaining all cells in each selected minute.
    b=a[a['size']>=30]
    blocks=[b.loc[b.j//6==i,['k','q']].to_numpy() for i in range(15)]
    slopes=[]
    for ids in rng.integers(0,15,(2000,15)):
        k,q=np.concatenate([blocks[i] for i in ids]).T
        keys=k//25
        pts=[(v*25+12.5,np.median(q[keys==v])) for v,n in zip(*np.unique(keys,return_counts=True)) if n>=5 and v>=17]
        slopes.append(np.polyfit(*zip(*pts),1)[0]*5280/3600)
    print('Minute block slope range',np.percentile(slopes,[2.5,97.5]))
    import matplotlib.pyplot as plt
    for metric,d in [('pooled',base),('dense',high)]:
        fig,ax=plt.subplots(figsize=(8,4),layout='constrained')
        for name,c in zip(['Persistence','Rusanov','LF','Upwind','MUSCL'],['#677580','#007673','#b65321','#484691','#ae3271']):
            ax.plot(d.index,d[name],marker='o',color=c,label=name,lw=2)
        ax.set(xticks=[10,30,60],xlabel='Forecast horizon (s)',ylabel='Mean absolute error (veh/mi)')
        ax.legend(loc='upper left',bbox_to_anchor=(1,.95),frameon=False)
        ax.spines[['top','right']].set_visible(False)
        fig.savefig(out/(metric+'.png'),dpi=220)
        plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.7,2.8),layout='constrained')
    z=loo.xs(60,level='horizon').Rusanov_minus_upwind
    t=['All five']+[str(i)+' s' for i in z.index]
    v=[base.loc[60,'Rusanov']-base.loc[60,'Upwind']]+z.tolist()
    ax.bar(t,v,color=['#007673' if x>=0 else '#b65321' for x in v],width=.58)
    ax.set_ylim(-8,15)
    ax.axhline(0,color='#24374b',lw=.7)
    ax.set(xlabel='Forecast omitted from the 60 s comparison',ylabel='MAE difference (veh/mi)')
    ax.spines[['top','right']].set_visible(False)
    for i,u in enumerate(v):ax.text(i,u+(.6 if u>=0 else -1.7),f'{u:+.2f}',ha='center')
    fig.savefig(out/'influence.png',dpi=235)
    plt.close(fig)
if __name__=='__main__': main()
