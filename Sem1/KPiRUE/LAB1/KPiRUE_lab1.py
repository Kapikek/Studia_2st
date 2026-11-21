# KPiRUE LAB1 — kod wyeksportowany z notebooka

# %%
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.linalg import lu, lu_factor, lu_solve, solve_triangular
from IPython.display import display

np.set_printoptions(precision=8, suppress=True)
plt.rcParams.update({"figure.figsize": (9, 5), "axes.grid": True, "font.size": 11})
OUT = Path("wyniki")
OUT.mkdir(exist_ok=True)
print("Interpreter:", sys.executable)


# %%
# Parametry użytkownika — numer albumu 53683.
NR_ALBUMU = 53683
E1_AC = 5.0  # V — roboczo według skryptu; opis instrukcji podaje 6 V.
E2_AC = 2.0  # V; oba źródła mają fazę 0 stopni.
TOL = 1e-9
MAX_ITER = 1000

if (isinstance(NR_ALBUMU, bool) or not isinstance(NR_ALBUMU, (int, np.integer))
        or NR_ALBUMU <= 0):
    raise ValueError("Wpisz własny dodatni, całkowity NR_ALBUMU w tej komórce.")
R_ALBUM = NR_ALBUMU / 10.0
print(f"Numer albumu: {NR_ALBUMU}; rezystancja zależna od albumu: {R_ALBUM:g} Ω")


# %%
def explicit_lu(A, b):
    P, L, U = lu(A)
    P_matlab = P.T
    y = solve_triangular(L, P_matlab @ b, lower=True, unit_diagonal=True)
    x = solve_triangular(U, y)
    return x, L, U, P_matlab


def iterative(A, b, method, tol=TOL, max_iter=MAX_ITER):
    if method not in ("Jacobi", "Gauss-Seidel"):
        raise ValueError("Nieznana metoda")
    A, b = np.asarray(A), np.asarray(b)
    if not np.isfinite(A).all() or not np.isfinite(b).all():
        raise ValueError("Dane muszą być skończone")
    if A.shape != (b.size, b.size) or b.ndim != 1 or np.any(np.diag(A) == 0):
        raise ValueError("Nieprawidłowe wymiary lub zerowa przekątna")
    x = np.zeros_like(b, dtype=np.result_type(A, b, float))
    history, residuals = [], []
    scale = max(np.linalg.norm(b, np.inf), np.finfo(float).eps)
    for _ in range(max_iter):
        old = x.copy()
        for i in range(b.size):
            values = old if method == "Jacobi" else x
            suma = sum(A[i, j] * values[j] for j in range(b.size) if j != i)
            x[i] = (b[i] - suma) / A[i, i]
        residual = np.linalg.norm(A @ x - b, np.inf) / scale
        history.append(x.copy())
        residuals.append(residual)
        if not np.isfinite(residual):
            raise RuntimeError(f"{method}: rozbieżność numeryczna")
        if residual < tol:
            break
    return {"x": x, "history": np.array(history), "residuals": np.array(residuals),
            "iterations": len(residuals), "converged": residuals[-1] < tol}


def save_plot(name):
    plt.tight_layout()
    plt.savefig(OUT / f"{name}.png", dpi=180)
    plt.show()
    plt.close()


def save_table(table, name):
    display(table)
    table.to_csv(OUT / f"{name}.csv", index=False)


# %%
R1, R2, R3, R4 = 5e3, R_ALBUM, 8e3, 2e3
Izr = 1e-3
g1, g2, g3, g4 = 1 / np.array([R1, R2, R3, R4])
G = np.array([[g1, -g1, 0], [-g1, g1+g2+g3, -g3], [0, -g3, g3+g4]])
b_dc = np.array([Izr, 0., 0.])
V_lu, L, U, P = explicit_lu(G, b_dc)
print("G [S]:", G, "\nb [A]:", b_dc, sep="\n")
print("L:\n", L, "\nU:\n", U, "\nP (P G = L U):\n", P)
print("Residuum LU [A]:", np.linalg.norm(G @ V_lu - b_dc, np.inf))
jacobi = iterative(G, b_dc, "Jacobi")
seidel = iterative(G, b_dc, "Gauss-Seidel")
for name, result in [("Jacobi", jacobi), ("Gauss-Seidel", seidel)]:
    print(name, "iteracje:", result["iterations"], "residuum:", result["residuals"][-1])
    if not result["converged"]:
        raise RuntimeError(f"{name}: nie osiągnięto tolerancji; zbadaj zbieżność.")
save_table(pd.DataFrame({"Wezel": [1, 2, 3], "LU_V": V_lu,
                        "Jacobi_V": jacobi["x"], "Gauss_Seidel_V": seidel["x"]}), "4_1_potencjaly")


# %%
for name, result in [("Jacobi", jacobi), ("Gauss-Seidel", seidel)]:
    plt.semilogy(np.arange(1, result["iterations"]+1), result["residuals"], label=name)
plt.axhline(TOL, color="black", linestyle=":", label="Tolerancja")
plt.xlabel("Numer iteracji"); plt.ylabel("Względne residuum (norma maksimum)")
plt.title("Zbieżność metod iteracyjnych"); plt.legend()
save_plot("4_1_residuum")
for name, result in [("Jacobi", jacobi), ("Gauss-Seidel", seidel)]:
    plt.plot(np.arange(1, result["iterations"]+1), result["history"][:, 0], label=name)
plt.axhline(V_lu[0], color="black", linestyle="--", label="LU")
plt.xlabel("Numer iteracji"); plt.ylabel("V1 [V]"); plt.legend()
save_plot("4_1_V1")


# %%
I_sweep = np.arange(41) * 0.5e-3
factor_dc = lu_factor(G)  # raz dla całego sweepu
V_sweep = np.empty((3, I_sweep.size))
for i, current in enumerate(I_sweep):
    rhs = b_dc.copy()
    rhs[0] = current
    V_sweep[:, i] = lu_solve(factor_dc, rhs)
save_table(pd.DataFrame({"Izr_mA": I_sweep*1000,
                        **{f"V{i+1}_V": V_sweep[i] for i in range(3)}}), "4_2_dc_sweep")
plt.plot(I_sweep*1000, V_sweep.T)
plt.xlabel("Iźr [mA]"); plt.ylabel("Potencjał [V]"); plt.legend(["V1", "V2", "V3"])
save_plot("4_2_dc_sweep")


# %%
Vzr, gain = 5., 0.5
A_mna = np.array([[g1, -g1, 0, -1, 0],
                  [-g1, g1+g2+g3, -g3, 1, 0],
                  [0, -g3, g3+g4, 0, 1],
                  [-1, 1, 0, 0, 0],
                  [0, gain, 1-gain, 0, 0]])
b_mna = np.array([Izr, 0., 0., Vzr, 0.])
x_mna, _, _, _ = explicit_lu(A_mna, b_mna)
v1, v2, v3, iv, ie = x_mna
I_res = np.array([(v1-v2)/R1, v2/R2, (v2-v3)/R3, v3/R4])
save_table(pd.DataFrame({"Wielkosc": ["V1", "V2", "V3", "IV", "IE"],
                        "Wartosc_SI": x_mna, "Jednostka": ["V", "V", "V", "A", "A"]}), "4_3_mna")
save_table(pd.DataFrame({"Prad": ["I1: 1->2", "I2: 2->0", "I3: 2->3", "I4: 3->0"],
                        "Wartosc_mA": I_res*1000}), "4_3_prady")
print("Residuum równań MNA (wiersze mają jednostki A lub V):", A_mna @ x_mna - b_mna)


# %%
R1_ac, R3_ac, R5_ac = 470., R_ALBUM, 1000.
L3, L4, C5 = 120e-3, 80e-3, 2.2e-6
f = np.logspace(1, 4, 3*101+1)
omega = 2*np.pi*f
b_ac = np.array([0, 0, 0, 0, 0, complex(E1_AC), complex(E2_AC)])

def ac_matrix(freq):
    w = 2*np.pi*freq
    yr1, yr3, yr5 = 1/R1_ac, 1/R3_ac, 1/R5_ac
    yl3, yl4, yc5 = 1/(1j*w*L3), 1/(1j*w*L4), 1j*w*C5
    return np.array([
        [yr1, -yr1, 0, 0, 0, 1, 0],
        [-yr1, yr1+yl3, -yl3, 0, 0, 0, 1],
        [0, -yl3, yl3+yr3, 0, -yr3, 0, 0],
        [0, 0, 0, yl4+yc5, -yl4, 0, -1],
        [0, 0, -yr3, -yl4, yr3+yl4+yr5, 0, 0],
        [1, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, -1, 0, 0, 0]], dtype=complex)

X_ac = np.empty((7, f.size), dtype=complex)
for i, freq in enumerate(f):
    A_ac = ac_matrix(freq)  # zależy od częstotliwości
    X_ac[:, i] = lu_solve(lu_factor(A_ac), b_ac)
V_ac = X_ac[:5]
v1_ac, v2_ac, v3_ac, v4_ac, v5_ac = V_ac
I_ac = np.array([(v1_ac-v2_ac)/R1_ac,
                 (v2_ac-v3_ac)/(1j*omega*L3),
                 (v3_ac-v5_ac)/R3_ac,
                 (v4_ac-v5_ac)/(1j*omega*L4),
                 1j*omega*C5*v4_ac, v5_ac/R5_ac])
I_names = ["IR1", "IL3", "IR3", "IL4", "IC5", "IR5"]
print(f"AC: {f.size} punktów; E1 = {E1_AC} V; E2 = {E2_AC} V")


# %%
# Moduły i fazy napięć, prądów źródeł i prądów gałęzi.
for values, labels, unit, scale, stem in [
    (V_ac, [f"V{i}" for i in range(1, 6)], "V", 1, "napiecia"),
    (X_ac[5:], ["IE1", "IE2"], "mA", 1000, "prady_zrodel"),
    (I_ac, I_names, "mA", 1000, "prady_galezi")]:
    plt.semilogx(f, np.abs(values.T)*scale)
    plt.xlabel("Częstotliwość [Hz]"); plt.ylabel(f"Moduł [{unit}]"); plt.legend(labels)
    save_plot(f"4_4_{stem}_modul")
    plt.semilogx(f, np.angle(values.T, deg=True))
    plt.xlabel("Częstotliwość [Hz]"); plt.ylabel("Faza [°]"); plt.legend(labels)
    save_plot(f"4_4_{stem}_faza")

all_ac = np.vstack([X_ac, I_ac])
all_names = [f"V{i}" for i in range(1, 6)] + ["IE1", "IE2"] + I_names
rows = []
for freq in [10, 100, 1000, 10000]:
    idx = np.argmin(abs(f-freq))
    for j, name in enumerate(all_names):
        rows.append({"f_Hz": f[idx], "Wielkosc": name,
                     "Modul_SI": abs(all_ac[j, idx]),
                     "Faza_deg": np.angle(all_ac[j, idx], deg=True),
                     "Jednostka": "V" if j < 5 else "A"})
save_table(pd.DataFrame(rows), "4_4_punkty_porownawcze")
# Pełne przebiegi do dalszej obróbki, bez utraty części zespolonej.
ac_export = {"f_Hz": f}
for name, values in zip(all_names, all_ac):
    ac_export[f"{name}_real_SI"] = values.real
    ac_export[f"{name}_imag_SI"] = values.imag
pd.DataFrame(ac_export).to_csv(OUT / "4_4_ac_pelne.csv", index=False)


# %%
# 4.1: równoległe połączenie R2 i (R3+R4), poprzedzone R1.
Rp = 1/(1/R2 + 1/(R3+R4))
v2_ref = Izr*Rp
V_ref = np.array([v2_ref+Izr*R1, v2_ref, v2_ref*R4/(R3+R4)])
np.testing.assert_allclose(V_lu, V_ref, rtol=1e-12, atol=1e-12)
for result in (jacobi, seidel):
    assert result["converged"]
    np.testing.assert_allclose(result["x"], V_ref, rtol=1e-7, atol=1e-9)
np.testing.assert_allclose(V_sweep, V_lu[:, None]*(I_sweep/Izr), rtol=1e-12, atol=1e-12)
np.testing.assert_allclose(A_mna @ x_mna, b_mna, atol=1e-12)
i1, i2, i3, i4 = I_res
np.testing.assert_allclose([i1-iv-Izr, -i1+i2+i3+iv, -i3+i4+ie], 0, atol=1e-12)
ir1, il3, ir3, il4, ic5, ir5 = I_ac
kcl_ac = np.array([ir1+X_ac[5], -ir1+il3+X_ac[6],
                   -il3+ir3, il4+ic5-X_ac[6], -ir3-il4+ir5])
np.testing.assert_allclose(kcl_ac, 0, atol=1e-11)
np.testing.assert_allclose(V_ac[0], E1_AC, atol=1e-11)
np.testing.assert_allclose(V_ac[1]-V_ac[3], E2_AC, atol=1e-11)
for idx, freq in enumerate(f):
    np.testing.assert_allclose(ac_matrix(freq) @ X_ac[:, idx], b_ac, atol=1e-11)
print("Kontrole obliczeń zakończone poprawnie.")


# %%
import json
summary_iterations = {}
for name, result in [("Jacobi", jacobi), ("Gauss-Seidel", seidel)]:
    summary_iterations[name] = {"iteracje": result["iterations"],
                               "residuum": float(result["residuals"][-1])}
(OUT / "iteracje.json").write_text(json.dumps(summary_iterations, indent=2))
for name, result in [("Jacobi", jacobi), ("Gauss_Seidel", seidel)]:
    pd.DataFrame({"iteracja": np.arange(1, result["iterations"]+1),
                  "residuum": result["residuals"]}).to_csv(OUT / f"zbieznosc_{name}.csv", index=False)
import sys
sys.path.insert(0, str(Path("narzedzia").resolve()))
from porownanie import run
podsumowanie_porownania = run()
display(pd.read_csv(OUT / "porownanie_4_1.csv"))
display(pd.read_csv(OUT / "porownanie_4_3.csv"))

