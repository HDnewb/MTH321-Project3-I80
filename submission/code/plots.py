"""Additional numerical exhibits regenerated from run outputs."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
out=Path('outputs')
def main():
    stats=pd.read_csv(out/'benchmarks.csv')
    fig,axes=plt.subplots(1,3,figsize=(13,3.8),layout='constrained')
    for ax,kind,unit,heading in zip(axes,['space','time','target'],['N','step_cap','seconds'],['Spatial refinement','Temporal refinement','Cost for a given error']):
        for m in ['Rusanov','Godunov','MUSCL']:
            b=stats[(stats.method==m)&(stats.test==kind)&(stats.N!=100)]
            ax.loglog(b[unit],b.L1,'o-',label=m)
        ax.set(title=heading,xlabel={'N':'Cells','step_cap':'Maximum time step','seconds':'Solve time (s)'}[unit],ylabel='Mean absolute error')
        ax.grid(alpha=.2)
    axes[2].axhline(.00005,color='grey',ls='--')
    axes[0].legend(fontsize=9)
    fig.savefig(out/'cost.png',dpi=190)
    plt.close(fig)
    df=pd.read_csv(out/'panel.csv')
    keep=df[df['size']>=10]
    fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained',sharey=True)
    for a,c,l in zip(ax,['k','q'],['Density (veh/mi)','Flow (veh/h)']):
        g=keep.pivot(index='j',columns='x',values=c).reindex(index=range(90),columns=range(35))
        im=a.imshow(g.T,origin='lower',extent=(0,900,0,1750),aspect='auto',interpolation='nearest')
        a.set(xlabel='Time (s)',title=l)
        fig.colorbar(im,ax=a,shrink=.82)
    ax[0].set_ylabel('Distance downstream (ft)')
    fig.savefig(out/'panel.png',dpi=180)
    plt.close(fig)
    p=pd.read_csv(out/'pooled.csv')
    fig,axes=plt.subplots(1,3,figsize=(12,4.2),layout='constrained')
    for ax,h in zip(axes,(10,30,60)):
        x=p.query('support==20 and width==25 and horizon==@h').iloc[0,3:].sort_values()
        ax.barh(x.index,x.values,color=['#007673']+['#9aafc2']*7)
        for i,v in enumerate(x):ax.text(v+1,i,f'{v:.2f}',va='center',fontsize=9)
        ax.set(xlim=(0,112),title=f'{h} s',xlabel='MAE (veh/mi)')
        ax.invert_yaxis()
        ax.spines[['top','right','left']].set_visible(False)
    fig.savefig(out/'all.png',dpi=210)
    plt.close(fig)
if __name__=='__main__':main()
