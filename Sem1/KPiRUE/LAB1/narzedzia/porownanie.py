"""Porównaj eksporty notebooka z rzeczywistymi wynikami ngspice."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]
OUT, SIM = BASE/'wyniki', BASE/'symulacje'

def run():
    op = np.loadtxt(SIM/'4_1_op.txt', skiprows=1)[1:]
    py = pd.read_csv(OUT/'4_1_potencjaly.csv')
    py['ngspice_V'] = op[:3]
    py['roznica_V'] = np.abs(py['LU_V']-op[:3])
    py.to_csv(OUT/'porownanie_4_1.csv', index=False)
    sweep = np.loadtxt(SIM/'4_2_sweep.txt', skiprows=1)
    sw_py = pd.read_csv(OUT/'4_2_dc_sweep.csv')
    np.testing.assert_allclose(sweep[:, 0]*1000, sw_py['Izr_mA'], atol=1e-10)
    dc_delta = np.abs(sw_py.iloc[:, 1:].to_numpy()-sweep[:, 1:])
    dc = pd.DataFrame({'Izr_mA': sweep[:, 0]*1000})
    fig, ax = plt.subplots(figsize=(8, 4.3))
    for i in range(3):
        name = f'V{i+1}'
        dc[f'{name}_Python_V'] = sw_py.iloc[:, i+1]
        dc[f'{name}_ngspice_V'] = sweep[:, i+1]
        dc[f'{name}_roznica_V'] = dc_delta[:, i]
        line, = ax.plot(sweep[:, 0]*1000, sw_py.iloc[:, i+1], label=f'{name} Python')
        ax.plot(sweep[::4, 0]*1000, sweep[::4, i+1], 'o', color=line.get_color(),
                fillstyle='none', label=f'{name} ngspice', markersize=5)
    ax.set(xlabel='Prąd źródła [mA]', ylabel='Potencjał [V]')
    ax.grid(alpha=.35); ax.legend(ncol=2, fontsize=9)
    fig.tight_layout(); fig.savefig(OUT/'porownanie_dc.png', dpi=180); plt.close(fig)
    dc.to_csv(OUT/'porownanie_4_2.csv', index=False)
    mna = np.loadtxt(SIM/'4_3_op.txt', skiprows=1)[1:]
    mp = pd.read_csv(OUT/'4_3_mna.csv')['Wartosc_SI'].to_numpy()
    ip = pd.read_csv(OUT/'4_3_prady.csv')['Wartosc_mA'].to_numpy()/1000
    mpy = np.r_[mp, ip]
    mt = pd.DataFrame({'wielkosc': ['V1','V2','V3','IV','IE','I1','I2','I3','I4'],
                       'Python_SI': mpy, 'ngspice_SI': mna, 'roznica_SI': abs(mpy-mna)})
    mt.to_csv(OUT/'porownanie_4_3.csv', index=False)
    ac = np.loadtxt(SIM/'4_4_ac.txt', skiprows=1)
    full = pd.read_csv(OUT/'4_4_ac_pelne.csv')
    names = ['V1','V2','V3','V4','V5','IE1','IE2','IR1','IL3','IR3','IL4','IC5','IR5']
    zpy = np.array([full[f'{n}_real_SI']+1j*full[f'{n}_imag_SI'] for n in names])
    zsp = (ac[:, 1::2]+1j*ac[:, 2::2]).T
    np.testing.assert_allclose(ac[:, 0], full['f_Hz'], rtol=1e-12)
    delta = abs(zpy-zsp)
    phase_error = (np.angle(zsp/zpy, deg=True)+180)%360-180
    rows=[]
    for freq in [10,100,1000,10000]:
        k=np.argmin(abs(ac[:,0]-freq))
        for j,name in enumerate(names):
            scale = 1 if j<5 else 1000
            rows.append({'f_Hz': freq, 'wielkosc':name, 'jednostka':'V' if j<5 else 'mA',
                         'modul_Python':abs(zpy[j,k])*scale, 'modul_ngspice':abs(zsp[j,k])*scale,
                         'faza_Python_deg':np.angle(zpy[j,k],deg=True),
                         'faza_ngspice_deg':np.angle(zsp[j,k],deg=True),
                         'roznica_modulu':abs(abs(zpy[j,k])-abs(zsp[j,k]))*scale,
                         'roznica_fazy_deg':phase_error[j,k]})
    pd.DataFrame(rows).to_csv(OUT/'porownanie_4_4_punkty.csv',index=False)
    export={'f_Hz': ac[:,0]}
    for j,name in enumerate(names):
        export[name+'_real_SI']=zsp[j].real; export[name+'_imag_SI']=zsp[j].imag
    pd.DataFrame(export).to_csv(OUT/'ngspice_ac_pelne.csv',index=False)
    for indices, stem, unit, scale in [(range(5),'napiecia','V',1),
            (range(5,7),'prady_zrodel','mA',1000),(range(7,13),'prady_galezi','mA',1000)]:
        fig,axs=plt.subplots(2,1,figsize=(8,6),sharex=True)
        for j in indices:
            line,=axs[0].semilogx(ac[:,0],abs(zpy[j])*scale,label=names[j])
            c=line.get_color()
            axs[0].semilogx(ac[::15,0],abs(zsp[j,::15])*scale,'o',color=c,fillstyle='none',ms=4)
            axs[1].semilogx(ac[:,0],np.angle(zpy[j],deg=True),color=c)
            axs[1].semilogx(ac[::15,0],np.angle(zsp[j,::15],deg=True),'o',color=c,fillstyle='none',ms=4)
        axs[0].set_ylabel(f'Moduł [{unit}]'); axs[1].set_ylabel('Faza [°]')
        axs[1].set_xlabel('Częstotliwość [Hz]'); axs[0].legend(ncol=3,fontsize=9)
        for a in axs:a.grid(alpha=.35)
        fig.tight_layout(); fig.savefig(OUT/f'porownanie_ac_{stem}.png',dpi=180);plt.close(fig)
    # Prądy w AC mają własne niezależne pomiary przez źródła 0 V w netliście.
    np.testing.assert_allclose(op[:3],py['LU_V'],rtol=1e-10,atol=1e-12)
    np.testing.assert_allclose(mna,mpy,rtol=1e-10,atol=1e-12)
    np.testing.assert_allclose(zsp,zpy,rtol=1e-9,atol=1e-11)
    report={'DC_op_max_V':float(py['roznica_V'].max()),
            'DC_sweep_max_V':float(dc_delta.max()),
            'MNA_max_V':float(abs(mna[:3]-mpy[:3]).max()),
            'MNA_max_A':float(abs(mna[3:]-mpy[3:]).max()),
            'AC_max_V':float(delta[:5].max()),'AC_max_A':float(delta[5:].max()),
            'AC_max_phase_deg':float(abs(phase_error).max()),
            'AC_max_relative_complex':float((delta/abs(zpy)).max()),
            'AC_points':len(ac), 'E1_V':5.,'E2_V':2.}
    (OUT/'podsumowanie_porownania.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    return report

if __name__=='__main__':run()
