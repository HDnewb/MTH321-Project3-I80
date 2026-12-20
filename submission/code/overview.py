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
    text(.5,.952,'Does a sharper traffic wave give a better forecast?',21,navy,True)
    text(.5,.902,'I-80 in Emeryville   /   13 April 2005   /   15 minutes of NGSIM vehicle trajectories',13,teal)
    centres=[.128,.376,.624,.872]
    panels=['Observe','Discretise','Verify','Forecast']
    for i,x in enumerate(centres):
        box(x-.112,.155,.224,.695,'#f7fafb','#96b4bf')
        box(x-.112,.785,.224,.065,navy if i<2 else teal,'none')
        text(x,.817,str(i+1)+'   '+panels[i],15,'white',True)
        if i<3:
            fig.add_artist(FancyArrowPatch((x+.111,.51),(x+.137,.51),arrowstyle='-|>',lw=1.6,mutation_scale=13,color=steel,transform=fig.transFigure))
    x,y,z,w=centres
    text(x,.738,'Through lanes 1–6',13,teal,True)
    text(x,.675,'35 cells of 50 ft each\n90 intervals of 10 s',12)
    a=pd.read_csv(out/'panel.csv')
    mat=a[a['size']>=10].pivot(index='j',columns='x',values='k').reindex(index=range(90),columns=range(35))
    ax=fig.add_axes([.063,.351,.155,.238])
    im=ax.imshow(mat,origin='lower',aspect='auto',extent=[0,1750,0,900],cmap='viridis',vmin=0,vmax=1000,interpolation='none')
    ax.set(xticks=[0,875,1750],yticks=[0,300,600,900],ylabel='Time (s)',xlabel='Distance (ft)')
    cb=fig.colorbar(im,cax=fig.add_axes([.056,.235,.144,.015]),orientation='horizontal',ticks=[0,500,1000])
    cb.set_label('Density (veh/mi)')
    text(y,.738,'LWR conservation law',12.6,teal,True)
    text(y,.67,r'$\rho_t + \partial_x q(\rho) = s$',16)
    text(y,.606,r'$q = v_f\rho(1-\rho/\rho_{max})$',14)
    for cy,head,body in [(.505,'Course methods','Signed upwind\nLax–Friedrichs\nRusanov\nLax–Wendroff'),(.28,'Extensions','Godunov\nMC-MUSCL + RK2\nWENO5 + RK3')]:
        box(y-.098,cy-.087,.196,.167,light,'none')
        text(y,cy+.052,head,12,teal,True)
        text(y,cy-.022,body,11.4,linespacing=1.24)
    text(z,.738,'Moving shock',13,teal,True)
    text(z,.675,'100 cells, T = 0.12\nExact cell means',12)
    r=pd.read_csv(out/'reference_check.csv').set_index('method')
    for i,m in enumerate(['Rusanov','Godunov','MUSCL']):
        v=r.loc[m,'shock_average']
        cy=.56-.102*i
        text(z,cy,m+'   %.6f'%v,11.5,navy,True)
        fig.add_artist(plt.Rectangle((z-.088,cy-.045),.176*v/.005,.021,fc=[steel,teal,amber][i],transform=fig.transFigure))
    text(z,.27,'Mean absolute error\nNormalised density',11.5)
    text(z,.197,'Table 4a',11,teal,True)
    text(w,.738,'Five forecast times',13,teal,True)
    text(w,.675,'Fit on the first 600 s\nSame targets per horizon',11.5)
    a=pd.read_csv(out/'pooled.csv').query('support==20 and width==25').set_index('horizon').drop(columns=['support','width'])
    for i,(h,row) in enumerate(a.iterrows()):
        cy=.556-.123*i
        name={'LF':'Lax–Friedrichs','Upwind':'Signed upwind'}.get(row.idxmin(),row.idxmin())
        text(w,cy,str(h)+' s   '+name,11.7,navy,True)
        text(w,cy-.046,'%.2f   (%.1f%% lower)'%(row.min(),100*(1-row.min()/row.Persistence)),12,teal)
    text(w,.197,'MAE (veh/mi) vs. persistence',10.4)
    box(.012,.018,.976,.105,light,'none')
    text(.5,.091,'MUSCL gave the smallest shock error of these three, yet no forecast horizon favoured it.',13,navy,True)
    text(.5,.049,'Representative calibration: 20 vehicle-seconds, 25 veh/mi bins. Omitting the 720 s forecast reverses the 60 s lead over Rusanov.',11.4)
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
