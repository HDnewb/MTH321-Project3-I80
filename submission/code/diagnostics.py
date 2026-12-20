"""Additional transport diagnostics on a unit periodic road."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import pandas as pd
from benchmarks import smooth, exact
from fv import step

def main():
    out = Path('outputs')
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), layout='constrained')
    rows = []
    for method in ('Rusanov','Godunov','MUSCL'):
        widths = 1/np.array([40,80,160,320])
        errors = []
        for n in [40,80,160,320]:
            u, _ = smooth(n,method,5e-5)
            errors.append(np.sqrt(np.mean((u-exact(n,.1))**2)))
        (order,_), cov = np.polyfit(np.log(widths), np.log(errors),1,cov=True)
        se = np.sqrt(cov[0,0])
        print(f'{method} L2 spatial slope {order:.4f}, SE {se:.4f}')
        axes[0].loglog(widths,errors,'o-',label=f'{method} {order:.2f} ± {se:.2f}')
        rows.extend((method,h,e,order,se) for h,e in zip(widths,errors))
    pd.DataFrame(rows,columns=['method','h','L2','slope','SE']).to_csv(out/'l2.csv',index=False)
    axes[0].set(xlabel='Cell width h', ylabel='L2 error',title='Grid refinement at T = 0.1')
    n = 100
    x = (np.arange(n)+.5)/n
    u = .4+.1*np.sin(2*np.pi*x)
    initial = u.copy()
    ratios, phases = [], []
    times = np.arange(251)*.004
    for t in times:
        ratios.append(u.mean()/initial.mean())
        phase = np.angle(np.fft.rfft(u)[1]/np.fft.rfft(initial)[1])
        phases.append(-phase/(2*np.pi)-.2*t)
        u,_ = step(u,'Upwind',.4,a=.2)
    assert np.max(np.abs(np.array(ratios)-1))<1e-12
    print('Upwind phase displacement at T=1 (road lengths)',phases[-1])
    pd.DataFrame(dict(time=times,mass_ratio=ratios,phase_error=phases)).to_csv(out/'transport.csv',index=False)
    for ax,scale in zip(axes[1:],['linear','log']):
        ax.plot(times,ratios,label='Signed upwind')
        ax.set(yscale=scale,ylim=(.98,1.02),xlabel='Dimensionless time',ylabel='Mass / initial mass',title=f'Periodic mass ({scale} scale)')
        ax.set_yticks([.99,1,1.01],labels=['0.99','1.00','1.01'])
        ax.minorticks_off()
    for ax in axes:
        ax.legend(fontsize=8)
        ax.grid(alpha=.2)
    fig.savefig(out/'transport.png',dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5,3.5),layout='constrained')
    methods = ['LF','Rusanov','Godunov','MUSCL']
    curves = {}
    for m in methods:
        u = np.where(x<.5,.15,.65)
        curves[m] = [u]
        for _ in range(30):
            u,_ = step(u,m,.4,bc=(.15,.65))
            curves[m].append(u)
    lines = [ax.plot(x,curves[m][0],label=m)[0] for m in methods]
    front = ax.axvline(.5,ls='--',color='black',label='Exact front')
    ax.set(xlim=(.37,.68),ylim=(.1,.7),xlabel='Dimensionless position',ylabel='Normalised density')
    ax.legend(loc='upper left',fontsize=8)
    def frame(i):
        for line,m in zip(lines,methods):
            line.set_ydata(curves[m][i])
        front.set_xdata([.5+.2*.004*i]*2)
        ax.set_title(f'Shock spreading   |   t = {.004*i:.3f}   |   step {i}/30')
    animation = FuncAnimation(fig,frame,frames=31)
    animation.save(out/'shock_evolution.gif',writer=PillowWriter(fps=7))
    plt.close(fig)
