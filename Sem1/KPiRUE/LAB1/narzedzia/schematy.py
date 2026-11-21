"""Rysunki obwodów zgodne z netlistami SPICE (bez pomocniczych sond 0 V)."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Polygon
OUT=Path(__file__).resolve().parents[1]/'wyniki'

def wire(ax,a,b):ax.plot([a[0],b[0]],[a[1],b[1]],color='black',lw=1.3)
def node(ax,p,label,offset=(.06,.12)):
 ax.plot(*p,'ko',ms=4);ax.text(p[0]+offset[0],p[1]+offset[1],label,fontsize=11,weight='bold')
def ground(ax,p):
 x,y=p
 for w,dy in [(.18,0),(.12,-.07),(.06,-.14)]:wire(ax,(x-w,y+dy),(x+w,y+dy))
def elem(ax,a,b,label,kind='R',textoffset=None):
 a,b=np.array(a,float),np.array(b,float);d=b-a;length=np.linalg.norm(d);u=d/length;n=np.array([-u[1],u[0]])
 c=(a+b)/2; half=.28
 wire(ax,a,c-half*u);wire(ax,c+half*u,b)
 if kind=='R':
  corners=[c-half*u-.10*n,c+half*u-.10*n,c+half*u+.10*n,c-half*u+.10*n]
  ax.add_patch(Polygon(corners,fill=False,lw=1.3))
 elif kind=='C':
  # Przewody do okładek.
  wire(ax,c-half*u,c-.05*u);wire(ax,c+.05*u,c+half*u)
  for s in [-1,1]:wire(ax,c+s*.05*u-.18*n,c+s*.05*u+.18*n)
 elif kind=='L':
  t=np.linspace(0,1,150);points=c+((t-.5)*.56)[:,None]*u+.12*np.sin(8*np.pi*t)[:,None]*n
  ax.plot(points[:,0],points[:,1],color='black',lw=1.3)
 elif kind in ['V','I','E']:
  if kind=='E':ax.add_patch(Polygon([c+.28*u,c+.20*n,c-.28*u,c-.20*n],fill=False,lw=1.3))
  else:ax.add_patch(Circle(c,.28,fill=False,lw=1.3))
  if kind=='I':ax.annotate('',xy=c+.17*u,xytext=c-.17*u,arrowprops={'arrowstyle':'->','lw':1.3})
  else:
   ax.text(*(c-.13*u),'+',ha='center',va='center',fontsize=11)
   ax.text(*(c+.13*u),'−',ha='center',va='center',fontsize=11)
 if textoffset is None:textoffset=(0,.23) if abs(u[0])>.5 else (.4,0)
 ax.text(c[0]+textoffset[0],c[1]+textoffset[1],label,ha='center',va='center',fontsize=10)

def finish(fig,ax,name,limits):
 ax.set_aspect('equal');ax.set_xlim(limits[:2]);ax.set_ylim(limits[2:]);ax.axis('off')
 fig.tight_layout(pad=.3);fig.savefig(OUT/name,dpi=200,bbox_inches='tight');plt.close(fig)
for mna in [False,True]:
 fig,ax=plt.subplots(figsize=(8,3.6));a,b,c=(0,2),(2,2),(4,2)
 elem(ax,(0,0),a,'Iźr = 1 mA','I',(-.9,0))
 elem(ax,a,b,'R1 = 5 kΩ');elem(ax,b,c,'R3 = 8 kΩ')
 elem(ax,b,(2,0),'R2\n5368,3 Ω','R',(.6,0));elem(ax,c,(4,0),'R4\n2 kΩ','R',(.45,0))
 wire(ax,(0,0),(4,0));ground(ax,(2,0))
 for pt,label in [(a,'1'),(b,'2'),(c,'3'),((2,0),'0')]:node(ax,pt,label)
 if mna:
  wire(ax,a,(0,3));wire(ax,b,(2,3));elem(ax,(2,3),(0,3),'Vźr = 5 V','V',(0,.4))
  wire(ax,c,(5.4,2));wire(ax,(4,0),(5.4,0));elem(ax,(5.4,2),(5.4,0),'E = 0,5\n(V3−V2)','E',(.85,0))
 finish(fig,ax,'schemat_mna.png' if mna else 'schemat_dc.png',(-1.6,7.4 if mna else 4.9,-.4,3.6 if mna else 2.6))
fig,ax=plt.subplots(figsize=(8,4))
elem(ax,(0,1.6),(0,3),'R1\n470 Ω','R',(-.55,0));elem(ax,(0,3),(3.4,3),'L3 = 120 mH','L')
elem(ax,(3.4,3),(3.4,1.6),'R3\n5368,3 Ω','R',(.55,0));elem(ax,(3.4,1.6),(3.4,0),'R5\n1 kΩ','R',(.5,0))
elem(ax,(1.4,1.6),(3.4,1.6),'L4 = 80 mH','L')
elem(ax,(1.4,1.6),(1.4,0),'C5\n2,2 μF','C',(-.55,0))
wire(ax,(0,3),(1.4,3));elem(ax,(1.4,3),(1.4,1.6),'E2 = 2 V','V',(.65,0))
elem(ax,(0,1.6),(0,0),'E1 = 5 V','V',(-.7,0));wire(ax,(0,0),(3.4,0));ground(ax,(1.4,0))
for pt,label in [((0,1.6),'1'),((0,3),'2'),((3.4,3),'3'),((1.4,1.6),'4'),((3.4,1.6),'5'),((1.4,0),'0')]:node(ax,pt,label)
finish(fig,ax,'schemat_ac.png',(-1.2,4.6,-.4,3.6))
