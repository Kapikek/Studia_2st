from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parents[1]/'wyniki'
plt.rcParams.update({'font.size':10, 'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(1,2,figsize=(9,3.1))
for name,fn in [('Jacobi','Jacobi'),('Gauss–Seidel','Gauss_Seidel')]:
 a=pd.read_csv(OUT/f'zbieznosc_{fn}.csv');ax[0].semilogy(a.iteracja,a.residuum,label=name)
ax[0].axhline(1e-9,color='black',ls=':',lw=1);ax[0].set(xlabel='Iteracja',ylabel='Względne residuum');ax[0].legend(fontsize=9)
# Przebiegi obliczone ponownie tymi samymi jawnymi wzorami, do zestawienia obok residuum.
g1,g2,g3,g4=1/np.array([5000,5368.3,8000,2000]);A=np.array([[g1,-g1,0],[-g1,g1+g2+g3,-g3],[0,-g3,g3+g4]]);b=np.array([.001,0,0])
for mode,label in [(0,'Jacobi'),(1,'Gauss–Seidel')]:
 x=np.zeros(3);history=[]
 for k in range(1000):
  old=x.copy()
  for i in range(3):
   values=x if mode else old;x[i]=(b[i]-sum(A[i,j]*values[j] for j in range(3) if j!=i))/A[i,i]
  history.append(x[0])
  if np.linalg.norm(A@x-b,np.inf)/.001<1e-9:break
 ax[1].plot(np.arange(1,len(history)+1),history,label=label)
ax[1].axhline(np.linalg.solve(A,b)[0],color='black',ls='--',lw=1,label='LU')
ax[1].set(xlabel='Iteracja',ylabel='V1 [V]');ax[1].legend(fontsize=9)
for a in ax:a.grid(alpha=.3)
fig.tight_layout();fig.savefig(OUT/'zbieznosc_zestawienie.png',dpi=200);plt.close(fig)
# Prądy źródeł i gałęzi na jednym czytelnym rysunku.
p=pd.read_csv(OUT/'4_4_ac_pelne.csv');s=pd.read_csv(OUT/'ngspice_ac_pelne.csv');f=p.f_Hz.to_numpy()
fig,axs=plt.subplots(2,2,figsize=(9,6))
for col,names in enumerate([['IE1','IE2'],['IR1','IL3','IR3','IL4','IC5','IR5']]):
 for name in names:
  z=p[name+'_real_SI'].to_numpy()+1j*p[name+'_imag_SI'].to_numpy()
  zs=s[name+'_real_SI'].to_numpy()+1j*s[name+'_imag_SI'].to_numpy()
  line,=axs[0,col].semilogx(f,abs(z)*1000,label=name);c=line.get_color()
  axs[0,col].semilogx(f[::18],abs(zs[::18])*1000,'o',color=c,fillstyle='none',ms=3)
  axs[1,col].semilogx(f,np.angle(z,deg=True),color=c)
  axs[1,col].semilogx(f[::18],np.angle(zs[::18],deg=True),'o',color=c,fillstyle='none',ms=3)
 axs[0,col].set_title('Prądy źródeł' if col==0 else 'Prądy gałęzi')
 axs[0,col].set_ylabel('Moduł [mA]');axs[1,col].set_ylabel('Faza [°]');axs[1,col].set_xlabel('Częstotliwość [Hz]')
 axs[0,col].legend(ncol=2,fontsize=8)
for a in axs.flat:a.grid(alpha=.3)
fig.tight_layout();fig.savefig(OUT/'ac_prady_zestawienie.png',dpi=200);plt.close(fig)
