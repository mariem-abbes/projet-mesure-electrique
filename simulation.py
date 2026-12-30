"""Chaîne de mesure monophasée : théorie, simulation et acquisition simulée.

Exécution :  python3 simulation.py            (résultats)
             python3 simulation.py --points   (points de la figure du rapport)
Aucune bibliothèque externe n'est nécessaire.
Ce programme est une simulation : il ne contient aucune mesure expérimentale.
"""
import sys
from math import sin, atan2, cos, pi, sqrt, floor

# %% Paramètres
U_SOURCE = 12.0      # tension efficace de la source (V)
FREQ = 50.0          # fréquence (Hz)
R = 22.0             # résistance de la charge (ohm)
L = 0.1              # inductance de la charge (H), bobine idéale
C = 47e-6            # condensateur de compensation (F)
R_SH = 1.0           # shunt (ohm)
K_DIV = 11.0         # rapport du diviseur : (100 k + 10 k) / 10 k
GAIN = 3.0           # gain de l'amplificateur inverseur : 30 k / 10 k
V_REF = 2.5          # référence de décalage (V)

PAS = 2e-6           # pas de calcul (s)
DUREE = 0.6          # durée simulée (s)
T_ETABLI = 0.2       # début du régime permanent (s)
T_E = 500e-6         # période d'échantillonnage (s)
RETARD = 112e-6      # délai entre les lectures de vA et de vS (s), à mesurer
N = 400              # nombre d'échantillons (10 périodes)

# %% Calcul théorique (shunt négligé)
def theorie(c=0.0, r_bobine=0.0):
    """Puissances calculées avec les nombres complexes."""
    w = 2 * pi * FREQ
    z_rl = complex(R + r_bobine, w * L)
    courant = U_SOURCE * (1 / z_rl + 1j * w * c)    # courant de la source
    s = U_SOURCE * courant.conjugate()              # puissance complexe
    return {"U": U_SOURCE, "I": abs(courant), "P": s.real, "Q": s.imag,
            "S": abs(s), "FP": s.real / abs(s)}

# %% Simulation temporelle (Runge-Kutta d'ordre 4)
def source(t):
    return U_SOURCE * sqrt(2) * sin(2 * pi * FREQ * t)

def derivees(t, i_l, u_c, avec_c):
    """Dérivées du courant de la bobine et de la tension du condensateur."""
    if avec_c:                                  # K fermé
        i_total = (source(t) - u_c) / R_SH
        return (u_c - R * i_l) / L, (i_total - i_l) / C
    return (source(t) - (R + R_SH) * i_l) / L, 0.0    # K ouvert

def simuler(avec_c):
    """Renvoie la tension de la charge (V) et le courant total (A)."""
    i_l = u_c = 0.0
    tension, courant = [], []
    for n in range(round(DUREE / PAS) + 1):
        t = n * PAS
        i = (source(t) - u_c) / R_SH if avec_c else i_l
        tension.append(source(t) - R_SH * i)
        courant.append(i)
        a1, b1 = derivees(t, i_l, u_c, avec_c)
        a2, b2 = derivees(t + PAS/2, i_l + PAS/2*a1, u_c + PAS/2*b1, avec_c)
        a3, b3 = derivees(t + PAS/2, i_l + PAS/2*a2, u_c + PAS/2*b2, avec_c)
        a4, b4 = derivees(t + PAS, i_l + PAS*a3, u_c + PAS*b3, avec_c)
        i_l += PAS/6 * (a1 + 2*a2 + 2*a3 + a4)
        u_c += PAS/6 * (b1 + 2*b2 + 2*b3 + b4)
    return tension, courant

# %% Grandeurs calculées à partir des signaux
def moyenne(x):
    return sum(x) / len(x)

def bilan(u, i):
    """U, I, P, |Q|, S et FP (la composante continue est retirée)."""
    um, im = moyenne(u), moyenne(i)
    veff = sqrt(moyenne([x*x for x in u]) - um*um)
    ieff = sqrt(moyenne([x*x for x in i]) - im*im)
    p = moyenne([x*y for x, y in zip(u, i)]) - um*im
    s = veff * ieff
    return {"U": veff, "I": ieff, "P": p, "Q": sqrt(max(0.0, s*s - p*p)),
            "S": s, "FP": p / s}

def reference(tension, courant):
    """Valeurs de référence sur le régime permanent."""
    debut, fin = round(T_ETABLI / PAS), round(DUREE / PAS)
    return bilan(tension[debut:fin], courant[debut:fin])

# %% Acquisition simulée (comme le ferait l'Arduino)
def can(v):
    """CAN 10 bits, référence 5 V : renvoie la tension relue."""
    code = max(0, min(1023, floor(v * 1024 / 5)))
    return code * 5 / 1024

def signaux_can(tension, courant):
    """Tensions vA et vS présentées aux entrées A0 et A1."""
    v_a = [V_REF + (u + R_SH*i) / K_DIV for u, i in zip(tension, courant)]
    v_s = [V_REF - GAIN * R_SH * i for i in courant]
    return v_a, v_s

def acquerir(tension, courant):
    """Compare les trois traitements : sans correction, délai, délai + shunt."""
    v_a, v_s = signaux_can(tension, courant)
    debut = round(T_ETABLI / PAS)
    pas_e, retard = round(T_E / PAS), round(RETARD / PAS)
    u = [K_DIV * (can(v_a[debut + k*pas_e]) - V_REF) for k in range(N + 1)]
    i = [(V_REF - can(v_s[debut + k*pas_e + retard])) / (GAIN * R_SH)
         for k in range(N)]
    r = RETARD / T_E
    u_interp = [u[k] + r * (u[k+1] - u[k]) for k in range(N)]
    u_charge = [u_interp[k] - R_SH * i[k] for k in range(N)]
    return {"Sans correction": bilan(u[:N], i),
            "Délai seul": bilan(u_interp, i),
            "Délai et shunt": bilan(u_charge, i)}

# %% Programme principal
def afficher(nom, r):
    print("  %-22s U=%.3f V  I=%.4f A  P=%.3f W  |Q|=%.3f var  S=%.3f VA  FP=%.3f"
          % (nom, r["U"], r["I"], r["P"], abs(r["Q"]), r["S"], r["FP"]))

def main():
    for avec_c in (False, True):
        print("\n" + ("Avec C (K fermé)" if avec_c else "Sans C (K ouvert)"))
        tension, courant = simuler(avec_c)
        afficher("Théorie", theorie(C if avec_c else 0.0))
        afficher("Simulation", reference(tension, courant))
        for nom, res in acquerir(tension, courant).items():
            afficher(nom, res)
        v_a, v_s = signaux_can(tension, courant)
        d = round(T_ETABLI / PAS)
        print("  vA : %.2f à %.2f V    vS : %.2f à %.2f V"
              % (min(v_a[d:]), max(v_a[d:]), min(v_s[d:]), max(v_s[d:])))
        if "--points" in sys.argv:
            print("".join("(%.1f,%.3f)" % (m * 0.5, courant[d + m*250])
                          for m in range(41)))

if __name__ == "__main__":
    main()
