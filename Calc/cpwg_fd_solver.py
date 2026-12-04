# 2D quasi-static finite-difference solver for grounded coplanar waveguide (CPWG)
# on the JLC04161H-1080 stack-up. Usage: python cpwg_fd_solver.py  (needs numpy, scipy)
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
from math import sqrt, pi, tanh, sinh
from scipy.special import ellipk
c0=299792458; e0=8.854e-12
H=76.4e-6; T=35e-6; ER=3.91; SM=15.24e-6; ERSM=3.8
def KK(k): return ellipk(k*k)/ellipk(1-k*k)
def analytic(W,G):
    a=W/2;b=W/2+G
    k=a/b; k1=tanh(pi*a/(2*H))/tanh(pi*b/(2*H))
    r=KK(k1)/KK(k)
    eeff=(1+ER*r)/(1+r)
    z=60*pi/sqrt(eeff)/(KK(k)+KK(k1))
    return z,eeff
def fd(W,G,mask=True,d=2.5e-6,side=0.8e-3,top=0.8e-3):
    Lx=W+2*G+2*side; nx=int(round(Lx/d)); ny=int(round((H+T+top)/d))
    x=(np.arange(nx)+.5)*d-Lx/2; y=(np.arange(ny)+.5)*d
    X,Y=np.meshgrid(x,y,indexing='ij')
    def build(diel):
        eps=np.ones((nx,ny))
        if diel:
            eps[Y<H]=ER
            if mask:
                cu=(Y>=H)&(Y<H+T)&((abs(X)<=W/2)|(abs(X)>=W/2+G))
                eps[(Y>=H)&(Y<H+SM)&~cu]=ERSM
                eps[(Y>=H+T)&(Y<H+T+SM)&((abs(X)<=W/2+SM)|(abs(X)>=W/2+G-SM))]=ERSM
        fixed=np.zeros((nx,ny),bool); val=np.zeros((nx,ny))
        cuT=(Y>=H)&(Y<H+T)
        sig=cuT&(abs(X)<=W/2); gnd=cuT&(abs(X)>=W/2+G)
        fixed|=sig|gnd; val[sig]=1
        fixed[:,0]=True  # bottom GND plane (inner1) at y~0
        return eps,fixed,val
    def cap(diel):
        eps,fixed,val=build(diel)
        N=nx*ny; idx=np.arange(N).reshape(nx,ny)
        rows=[];cols=[];data=[];b=np.zeros(N); diag=np.zeros(N)
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            i0=slice(max(0,-dx),nx-max(0,dx)); j0=slice(max(0,-dy),ny-max(0,dy))
            i1=slice(max(0,dx),nx-max(0,-dx) if max(0,-dx) else nx); j1=slice(max(0,dy),ny-max(0,-dy) if max(0,-dy) else ny)
            i1=slice(i0.start+dx,i0.stop+dx); j1=slice(j0.start+dy,j0.stop+dy)
            e=2*eps[i0,j0]*eps[i1,j1]/(eps[i0,j0]+eps[i1,j1])
            p=idx[i0,j0].ravel(); q=idx[i1,j1].ravel(); ef=e.ravel()
            diag_add=np.bincount(p,ef,N); diag+=diag_add
            fq=fixed.ravel()[q]
            rows.append(p[~fq]);cols.append(q[~fq]);data.append(-ef[~fq])
            np.add.at(b,p[fq],ef[fq]*val.ravel()[q[fq]])
        # outer boundary (Neumann sides/top, approx open) -> nothing added
        A=sp.csr_matrix((np.concatenate(data),(np.concatenate(rows),np.concatenate(cols))),shape=(N,N))+sp.diags(diag)
        free=~fixed.ravel()
        A=A[free][:,free]; phi=val.ravel().copy()
        phi[free]=spl.spsolve(A.tocsc(),b[free])
        phi=phi.reshape(nx,ny)
        ex=np.diff(phi,axis=0); ey=np.diff(phi,axis=1)
        epx=2*eps[1:]*eps[:-1]/(eps[1:]+eps[:-1]); epy=2*eps[:,1:]*eps[:,:-1]/(eps[:,1:]+eps[:,:-1])
        Wn=(epx*ex**2).sum()+(epy*ey**2).sum()   # energy*2/e0 per unit length (d cancels in 2D)
        return e0*Wn
    C=cap(True); C0=cap(False)
    return 1/(c0*sqrt(C*C0)), C/C0
if __name__=='__main__':
    import sys
    for W,G in [(0.11,0.15),(0.12,0.15),(0.12,0.10),(0.13,0.15)]:
        za,ea=analytic(W*1e-3,G*1e-3)
        zf,ef=fd(W*1e-3,G*1e-3,False); zm,em=fd(W*1e-3,G*1e-3,True)
        print(f"W={W:.3f} G={G:.3f}  analytic(t=0)={za:5.1f}  FD nomask={zf:5.1f} (eeff {ef:.2f})  FD mask={zm:5.1f} (eeff {em:.2f})",flush=True)
