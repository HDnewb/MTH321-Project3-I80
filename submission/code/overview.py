"""Report overview drawn from the same outputs as Tables 4a, 8 and Fig. 14."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import pandas as pd
from pathlib import Path

def main():
    out=Path('outputs')
    navy,teal,steel,light,amber='#17374c','#007673','#4b7693','#e6f3f1','#bc5b2a'
    plt.rcParams.update({'font.size':10,'text.color':navy,'axes.edgecolor':steel,'axes.labelcolor':navy,'xtick.color':navy,'ytick.color':navy,'pdf.fonttype':42})
    fig=plt.figure(figsize=(12,8.25))
    def text(x,y,t,size=11,c=navy,b=False,**kw):
        fig.text(x,y,t,fontsize=size,color=c,weight='bold' if b else 'normal',ha='center',va='center',**kw)
    def box(x,y,w,h,fc,ec):
        fig.add_artist(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.004,rounding_size=0.011',fc=fc,ec=ec,lw=1,transform=fig.transFigure,zorder=-1))
    text(.5,.959,'Does a sharper traffic wave give a better forecast?',21,navy,True)
    def arrow(x,y,u,v):
        fig.add_artist(FancyArrowPatch((x,y),(u,v),arrowstyle='-|>',mutation_scale=14,
                                      color=teal,lw=1.6,transform=fig.transFigure))
    left,mid,right=.163,.5,.837
    titles=['I-80 observations','Traffic model','Numerical methods',
            'Numerical verification','Ramp experiment','Forecast evaluation']
    for i,x in enumerate([left,mid,right,right,mid,left]):
        top=.903 if i<3 else .488
        box(x-.151,top-.343,.302,.343,'#f8fbfb','#98b6bc')
        box(x-.151,top-.051,.302,.051,navy if i<3 else teal,'none')
        text(x,top-.026,f'{i+1}   {titles[i]}',14.3,'white',True)
    for x in (left,mid):
        arrow(x+.151,.732,x+.186,.732)
        arrow(x+.186,.31,x+.151,.31)
    arrow(right,.558,right,.492)

    # Through-lane density by grid cell. Gaps have insufficient support.
    panel=pd.read_csv(out/'panel.csv')
    mat=panel[panel['size']>=10].pivot(index='j',columns='x',values='k').reindex(index=range(90),columns=range(35))
    text(left,.817,'NGSIM  /  Emeryville, CA',13,teal,True)
    ax=fig.add_axes([.073,.654,.17,.129])
    im=ax.imshow(mat,origin='lower',extent=(0,1750,0,900),aspect='auto',
                 cmap='viridis',interpolation='none',vmin=0,vmax=1000)
    ax.set(xticks=[0,875,1750],yticks=[0,450,900],ylabel='Time (s)')
    ax.tick_params(labelsize=10,pad=1)
    fig.colorbar(im,cax=fig.add_axes([.254,.654,.009,.129]),ticks=[0,500,1000])
    text(left,.591,'Distance (ft)   ·   Colour: veh/mi',11.6)

    text(mid,.814,'LWR conservation law',13,teal,True)
    text(mid,.758,r'$\rho_t+\partial_x q(\rho)=s$',17)
    text(mid,.706,r'$q(\rho)=v_f\rho(1-\rho/\rho_{max})$',15)
    text(mid,.646,'35 cells × 50 ft   /   10 s bins',12.4,navy,True)
    text(mid,.595,'Fit on the first 600 s. Hold both\nboundaries fixed per forecast.',11.7)

    text(right,.812,'Classroom schemes',13,teal,True)
    text(right,.747,'Signed upwind  ·  Lax–Friedrichs\nRusanov  ·  Lax–Wendroff',12.5)
    text(right,.672,'Extensions',13,teal,True)
    text(right,.609,'Godunov  ·  MC-MUSCL + RK2\nWENO5 + RK3',12.5)

    # Separate smooth-error fits and measured reference-machine times.
    b=pd.read_csv(out/'benchmarks.csv')
    m=b[b.method=='MUSCL']
    space=m.query("test=='space' and N!=100")
    time=m.query("test=='time'")
    ps=np.polyfit(np.log(1/space.N),np.log(space.L1),1)[0]
    pt=np.polyfit(np.log(time.step_cap),np.log(time.L1),1)[0]
    text(right,.399,f'MUSCL orders   {ps:.2f} space / {pt:.2f} time',11.4,navy,True)
    text(right,.348,'CFL test  ·  linear mode after 14 steps',11.4,teal)
    text(right,.305,'c = 0.9: ×0.044     c = 1.1: ×12.84',12)
    text(right,.253,r'Smooth $L^1 \leq 5\times10^{-5}$   /   Table 3',12,teal,True)
    text(right,.189,'MUSCL     40 cells     0.50 ms\nGodunov   640 cells     4.63 ms',12)

    # Synthetic metering comparison. Only the cap changes.
    text(mid,.396,'Synthetic merge at 900 s',12.8,navy,True)
    ledgers=[pd.read_csv(out/f'ledger_{cap}.csv').iloc[-1] for cap in [540,180]]
    for y,cap,row in zip([.331,.27],[540,180],ledgers):
        text(.393,y,str(cap),11.5)
        start=.425
        for value,col in [(row.road_veh,steel),(row.ramp_queue_veh,teal)]:
            width=value*.00185
            fig.add_artist(plt.Rectangle((start,y-.021),width,.042,fc=col,transform=fig.transFigure))
            text(start+width/2,y,f'{value:.1f}',10.6,'white',True)
            start+=width
    text(.395,.215,'Cap (veh/h)',10.6)
    text(.499,.215,'Road',11,steel,True)
    text(.591,.215,'Ramp',11,teal,True)
    text(mid,.168,'Vehicle counts  ·  Balance error < 10⁻⁸',11.3)

    a=pd.read_csv(out/'pooled.csv').query('support==20 and width==25').set_index('horizon').drop(columns=['support','width'])
    text(left,.399,'Best pooled MAE (veh/mi)',12.8,navy,True)
    for i,(h,row) in enumerate(a.iterrows()):
        cy=.342-i*.052
        name={'LF':'LF','Upwind':'Upwind'}.get(row.idxmin(),row.idxmin())
        for x,t in zip([.047,.121,.195,.265],[f'{h} s',name,f'{row.min():.2f}',f'{100*(1-row.min()/row.Persistence):.1f}%']):
            text(x,cy,t,11.7,teal if x==.265 else navy,x==.195)
    text(left,.179,'Reduction vs. persistence',11.5,teal)
    shock=pd.read_csv(out/'reference_check.csv').set_index('method').shock_average
    omission=pd.read_csv(out/'omit_one.csv').query('omitted==720 and horizon==60').iloc[0]
    box(.012,.013,.976,.098,light,'none')
    text(.5,.081,f'Godunov cut cell-average shock error by {100*(1-shock.Godunov/shock.Rusanov):.0f}% vs. Rusanov, but never led the I-80 forecasts.',13.4,navy,True)
    text(.5,.04,f'Omitting the 720 s forecast put Rusanov ahead of signed upwind by {-omission.Rusanov_minus_upwind:.2f} veh/mi at 60 s. All five forecasts share one afternoon.',11.6)
    for ext in ['pdf','png']:
        fig.savefig(Path('../figures')/('overview.'+ext),dpi=200)
    plt.close(fig)
    fig=plt.figure(figsize=(5,4.4))
    ax=fig.add_axes([0,0,1,1],xlim=(0,1),ylim=(0,1))
    ax.axis('off')
    def node(x,y,t):
        ax.text(x,y,t,ha='center',va='center',fontsize=13,bbox=dict(boxstyle='round,pad=.3',ec=navy,fc='white'))
    def arrow(x,y,u,v):
        ax.annotate('',(u,v),(x,y),arrowprops=dict(arrowstyle='->',color=navy))
    for i,label in enumerate([r'Initialise $U^0$, $t=0$',r'$t<T$?', 'Choose step and fill boundaries','Reconstruct and compute fluxes','Advance stages; retry WENO if needed','Check, record and advance time']):
        y=.94-.17*i
        node(.52,y,label)
        if i<5: arrow(.52,y-.037,.52,y-.13)
    node(.89,.77,'Return')
    arrow(.59,.77,.79,.77)
    ax.text(.65,.79,'no')
    ax.text(.54,.67,'yes')
    ax.plot([.21,.028,.028],[.09,.09,.77],color=navy,lw=1,zorder=0)
    arrow(.028,.77,.45,.77)
    fig.savefig('../figures/fig01.pdf')
    plt.close(fig)
