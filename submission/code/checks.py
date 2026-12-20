"""Synthetic merge and finite-volume reference checks for Traffic Flow on I-80.
Requires numpy and matplotlib. Run python checks.py from the package folder.
All distances in km and times in s in the ramp experiment. No NGSIM inputs.
"""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

out = Path('outputs')
out.mkdir(exist_ok=True)

def ramp(cap):
    # One equivalent lane, quadratic fundamental diagram. Mainline has priority.
    dx, dt, v, jam, N, j = .01, .2, 72., 120., 120, 50
    tau = dt/3600
    Q = v*jam/4
    assert tau*v/dx <= .45
    demand, arrivals = 1080., 540.
    rho = np.full(N, jam/2*(1-np.sqrt(1-demand/Q)))
    q = lambda x: v*x*(1-x/jam)
    wait = entered = upstream = departed = 0.
    mass0 = dx*rho.sum()
    data, profiles = [], []
    for i in range(4501):
        t = i*dt
        mass = dx*rho.sum()
        residual = mass-mass0-upstream-entered+departed
        assert abs(residual) < 1.e-8 and abs(entered+wait-arrivals*t/3600)<1.e-8
        assert rho.min()>=0 and rho.max()<=jam and wait>=-1.e-9
        if i%5==0:
            data.append([t,mass,wait,entered,upstream,departed,residual])
            profiles.append(rho.copy())
        if i==4500: break
        send, receive = q(np.minimum(rho,jam/2)), q(np.maximum(rho,jam/2))
        flux = np.empty(N+1)
        flux[0] = min(demand,receive[0])
        flux[1:N] = np.minimum(send[:-1],receive[1:])
        flux[N] = min(send[-1], 1020. if 180 <= t < 660 else Q)
        new = min(cap,arrivals+wait/tau,max(0.,receive[j]-flux[j]))
        wait += (arrivals-new)*tau
        entered += new*tau
        upstream += flux[0]*tau
        departed += flux[-1]*tau
        rho -= tau/dx*np.diff(flux)
        rho[j] += tau/dx*new
    data = np.array(data)
    np.savetxt(out/f'ledger_{cap}.csv',data,header='time_s,road_veh,ramp_queue_veh,admitted_veh,mainline_in_veh,exit_veh,road_residual_veh',comments='',delimiter=',',fmt='%.12g')
    return np.array(profiles),data

def riemann(name,fan):
    h,T=.01,.12
    a,b=(.8,.2) if fan else (.15,.65)
    u=np.repeat([a,b],50)
    x=(np.arange(100)+.5)*h
    q=lambda u:u*(1-u)
    def step(u,dt):
        w=np.r_[a,u,b]
        slope=np.zeros_like(w)
        if name=='MUSCL':
            d=np.diff(w)
            z=np.stack((2*d[:-1],(d[:-1]+d[1:])/2,2*d[1:]))
            slope[1:-1]=np.minimum(0,z.max(axis=0))+np.maximum(0,z.min(axis=0))
        l,r=(w+slope/2)[:-1],(w-slope/2)[1:]
        f=(q(l)+q(r))/2
        if name=='Rusanov': f-=(r-l)/2
        elif name=='Classical LF': f-=h/dt*(r-l)/2
        elif name=='Lax-Wendroff': f-=dt/h*(1-l-r)*(q(r)-q(l))/2
        else: f=np.minimum(q(np.minimum(l,.5)),q(np.maximum(r,.5)))
        return u-dt/h*np.diff(f)
    t=0.
    while t<T-1.e-13:
        dt=min(.45*h,T-t)
        z=step(u,dt)
        u=(u+step(z,dt))/2 if name=='MUSCL' else z
        t+=dt
    assert abs(h*u.sum()-(a+b)/2-T*(q(a)-q(b)))<1e-12
    if not fan:
        front=.5+(1-a-b)*T
        point=np.where(x<front,a,b)
        avg=b+(a-b)*np.clip((front-(x-h/2))/h,0,1)
    else:
        left,right=.5+(1-2*a)*T,.5+(1-2*b)*T
        point=np.clip(.5-(x-.5)/(2*T),b,a)
        F=lambda s: a*s-(np.maximum(s-left,0)**2-np.maximum(s-right,0)**2)/(4*T)
        avg=np.diff(F(np.linspace(0,1,101)))/h
    return np.mean(abs(u-point)),np.mean(abs(u-avg)),u

def main():
    sols={}
    with open(out/'reference_check.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['method','shock_centre','shock_average','fan_centre','fan_average'])
        for label in ['Rusanov','Classical LF','Lax-Wendroff','Godunov','MUSCL']:
            a,b,u=riemann(label,False)
            c,d,_=riemann(label,True)
            sols[label]=u
            w.writerow([label,a,b,c,d])
            print(label,a,b,c,d)
    plt.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.labelcolor':'#18304b','text.color':'#18304b','axes.edgecolor':'#8295a4'})
    fig,ax=plt.subplots(figsize=(7.65,2.35),layout='constrained')
    x=(np.arange(100)+.5)/100
    ax.step([.46,.524,.6],[.15,.65,.65],where='post',color='#172d43',lw=1.4,label='Exact shock')
    ax.axvspan(.52,.53,color='#dce9ed',zorder=-2)
    for k,mark,col in [('Rusanov','o','#cc682d'),('Godunov','s','#007974'),('MUSCL','^','#495caa')]:
        ax.plot(x,sols[k],mark+'-',lw=1.1,ms=4,color=col,label=k)
    ax.plot(.525,.45,'x',ms=9,color='#111111',mew=1.5,label='Exact mean in cut cell')
    ax.set(xlim=(.465,.585),ylim=(.1,.72),xlabel='Position on the unit road',ylabel='Density')
    ax.legend(bbox_to_anchor=(1.01,.95),loc='upper left',frameon=False,fontsize=9)
    fig.savefig(out/'shock.png',dpi=240)
    plt.close(fig)
    cases=[ramp(c) for c in (540,180)]
    fig,axs=plt.subplots(1,2,figsize=(8.2,3.3),sharey=True,layout='constrained')
    for ax,(r,d),cap in zip(axs,cases,(540,180)):
        print(cap,'peak road',d[:,1].max(),'ledger at 660 and 900',d[660],d[-1],'residual',abs(d[:,-1]).max())
        inds=np.where(r[:,49]>=60)[0]
        print('congested by ramp',inds[[0,-1]] if inds.size else 'never')
        im=ax.imshow(r,origin='lower',extent=(0,1.2,-.5,900.5),aspect='auto',vmin=0,vmax=120,cmap='viridis',interpolation='nearest')
        ax.axvline(.5,color='white',lw=1.4,ls='--')
        ax.plot([1.2,1.2],[180,660],color='#d05722',clip_on=False,lw=3)
        ax.set(xticks=[0,.25,.5,.75,1.,1.2],yticks=[0,180,360,540,660,900],xlabel='Downstream distance (km)',title=f'Meter cap {cap} veh/h')
    axs[0].set_ylabel('Time (s)')
    fig.colorbar(im,ax=axs,label='Density (veh/km)',shrink=.95)
    fig.savefig(out/'ramp.png',dpi=250)
    plt.close(fig)

if __name__=='__main__': main()
