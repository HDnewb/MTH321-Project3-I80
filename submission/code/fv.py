"""Finite-volume traffic schemes. Use density/jam and Courant number vf*dt/dx."""
import numpy as np

def q(u):
    return u*(1-u)

def weno(u):
    a,b,c,d,e = u[:-4],u[1:-3],u[2:-2],u[3:-1],u[4:]
    p=(2*a-7*b+11*c)/6
    r=(-b+5*c+2*d)/6
    s=(2*c+5*d-e)/6
    s0=13/12*(a-2*b+c)**2+.25*(a-4*b+3*c)**2
    s1=13/12*(b-2*c+d)**2+.25*(b-d)**2
    s2=13/12*(c-2*d+e)**2+.25*(3*c-4*d+e)**2
    A=.1/(1e-6+s0)**2
    B=.6/(1e-6+s1)**2
    C=.3/(1e-6+s2)**2
    return (A*p+B*r+C*s)/(A+B+C)

def face_flux(u,method,c,bc=None,a=0):
    # None means periodic. Otherwise the two exterior states are fixed.
    m=3 if method=='WENO5' else 2 if method=='MUSCL' else 1
    v=np.concatenate((u[-m:],u,u[:m])) if bc is None else np.concatenate((np.full(m,bc[0]),u,np.full(m,bc[1])))
    if method=='WENO5':
        L=weno(v[:-1])
        R=weno(v[:0:-1])[::-1]
        if bc is not None:
            L[0],R[-1]=bc
    elif method=='MUSCL':
        d=np.diff(v)
        p,r,s=2*d[:-1],.5*(d[1:]+d[:-1]),2*d[1:]
        z=np.maximum(0,np.minimum(p,np.minimum(r,s)))+np.minimum(0,np.maximum(p,np.maximum(r,s)))
        if bc is not None: z[0]=z[-1]=0
        L=v[1:-2]+z[:-1]/2
        R=v[2:-1]-z[1:]/2
    else:
        L,R=v[:-1],v[1:]
    if method=='Upwind': return a*(L if a>=0 else R)
    if method=='LF': return .5*(q(L)+q(R)-(R-L)/c)
    if method=='Rusanov': return .5*(q(L)+q(R)-(R-L))
    if method=='LW': return .5*(q(L)+q(R)-c*(1-L-R)*(q(R)-q(L)))
    if method not in ('MUSCL','Godunov','WENO5'): raise ValueError(method)
    return np.minimum(q(np.minimum(L,.5)),q(np.maximum(R,.5)))

def step(u,method,c,bc=None,a=0,src=None):
    assert 0<c<=1
    retries=0
    def euler(x,k):
        nonlocal retries
        v=x-c*np.diff(face_flux(x,method,c,bc,a))
        if src is not None: v+=src(k)
        if method=='WENO5' and (v.min() < -1e-12 or v.max()>1+1e-12):
            retries+=1
            v=x-c*np.diff(face_flux(x,'Godunov',c,bc))
        return v
    v=euler(u,0)
    if method=='MUSCL': v=(u+euler(v,1))/2
    if method=='WENO5':
        v=(3*u+euler(v,1))/4
        v=(u+2*euler(v,.5))/3
    return v,retries

