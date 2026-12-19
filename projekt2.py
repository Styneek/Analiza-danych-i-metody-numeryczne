# Wzór na falę:
#   Q(t) = Q0 + A * t^alpha * exp(-beta * t)

# gdzie:
#   Q(t)  - ile wody płynie w rzece w chwili t [m3/s]
#   t     - czas od ulewy [h]
#   Q0    - ile wody płynie normalnie, przed ulewą (dane: 12)
#   A     - jak wysoka jest fala
#   alpha - jak szybko fala rośnie
#   beta  - jak szybko fala opada

# t^alpha rośnie, exp(-beta*t) maleje, razem wychodzi "górka".
# A, alpha i beta nie znamy, trzeba je znaleźć z pomiarów.

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize, minimize_scalar, brentq

# Dane z zadania

Q0 = 12.0        # normalny przepływ przed ulewą [m3/s]
Q_ALARM = 35.0   # powyżej tego jest alarm [m3/s]

t_data = np.array([0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.5, 8.0, 10.0, 13.0, 16.0])          # kiedy mierzono [h]
Q_data = np.array([13.3, 19.5, 31.8, 46.7, 52.7, 53.5, 49.6, 42.8, 32.0, 21.1, 16.5])  # ile wtedy płynęło [m3/s]


# 1. SZUKANIE A, alpha, beta

# wzór na falę, liczy Q dla danego t
def model(t, A, alpha, beta):
    t = np.asarray(t, dtype=float) # zamiana t na tablicę liczb z przecinkiem
    return Q0 + A * t**alpha * np.exp(-beta * t)


# J mówi, jak bardzo wzór myli się względem pomiarów 
# minimize będzie zmieniać A, alpha, beta tak, żeby J było jak najmniejsze
def J(params):
    A, alpha, beta = params   
    # liczymy wzór w chwilach pomiarów, odejmujemy od pomiarów
    # podnosimy błędy do kwadratu i sumujemy
    # kwadrat, żeby błędy +2 i -2 się nie zerowały
    return np.sum((Q_data - model(t_data, A, alpha, beta)) ** 2)

# to jest po to zeby komputer nie wybrał które daja bez sensu krztałt fali 
bounds = [(1e-6, 1000.0),   # A     od 0.000001 do 1000 -> A > 0, żeby fala szła w górę
          (1.05, 10.0),     # alpha od 1.05 do 10       -> alpha > 1, żeby fala zaczynała się łagodnie
          (1e-6, 5.0)]      # beta  od 0.000001 do 5    -> beta > 0, żeby fala w końcu opadła

# warunek z zadania: szczyt fali ma być przed 24 h
# szczyt jest w chwili t = alpha/beta, więc:
#   alpha / beta <= 24          | mnożymy obie strony przez beta, żeby nie było dzielenia
#   alpha <= 24 * beta          | przenosimy alpha na prawą stronę
#   0 <= 24 * beta - alpha
# czyli 24*beta - alpha ma wyjść >= 0
def warunek_24h(params):
    A, alpha, beta = params
    return 24 * beta - alpha   


# przekazujemy warunek do minimize:
#   "type": "ineq" -> nierówność, czyli wynik funkcji ma być >= 0
#   "fun"          -> która funkcja to liczy
constraints = [{"type": "ineq", "fun": warunek_24h}]

# dwa różne starty [A, alpha, beta], jak z obu wyjdzie to samo, to wynik jest pewny
starts = {
    "x0 nr 1": np.array([5.0, 2.0, 0.5]),    # A=5,  alpha=2, beta=0.5
    "x0 nr 2": np.array([50.0, 4.0, 1.5]),   # A=50, alpha=4, beta=1.5
}

print("=" * 65)
print("1. ESTYMACJA PARAMETRÓW (SLSQP)")
print("=" * 65)
results = {}   # tu zapisujemy wynik z każdego startu
for name, x0 in starts.items():   # 2 obroty: raz dla "x0 nr 1", raz dla "x0 nr 2"
    # szukamy A, alpha, beta z najmniejszym J, zaczynając od x0
    res = minimize(J, x0, method="SLSQP", bounds=bounds, # J = suma bledów, x0 = od jakich A, alpha, beta zaczyna 
                   constraints=constraints, # warunek ze szczyt ma byc przed 24h        
                   options={"ftol": 1e-12, "maxiter": 1000}) # ftol stopuje, maxiter max 1000 krokow
    results[name] = res   # zapisujemy wynik pod nazwą startu
    A, a, b = res.x       # res.x = znalezione [A, alpha, beta], rozdzielamy żeby łatwo wypisać
    print(f"{name} = {x0}")
    print(f"  success = {res.success}  ({res.message})")
    print(f"  A* = {A:.4f},  alpha* = {a:.4f},  beta* = {b:.4f},  J = {res.fun:.4f}")
    print(f"  ograniczenie 24*beta - alpha = {24 * b - a:.4f} (>= 0)")

# bierzemy wynik z mniejszym J
# min porównuje wyniki po tym, co zwraca funkcja wartosc_J, czyli po J
def wartosc_J(wynik):
    return wynik.fun   # wynik.fun = J dla znalezionych parametrów


best = min(results.values(), key=wartosc_J)   # z obu wyników bierzemy ten z mniejszym J
A_opt, alpha_opt, beta_opt = best.x           # ostateczne A, alpha, beta (_opt = najlepsze), reszta programu używa tylko tych


# wzór z najlepszymi A, alpha, beta
def Q(t):
    return model(t, A_opt, alpha_opt, beta_opt)


# 2. JAK DOBRZE PASUJE

Q_hat = Q(t_data)            # co wychodzi z wzoru w chwilach pomiarów
resid = Q_data - Q_hat       # błąd w każdym punkcie (pomiar - wzór)
n = len(Q_data)              # liczba pomiarów

# RMSE - średni błąd w m3/s
rmse = np.sqrt(np.sum(resid**2) / n)

# R^2 - jak dobrze wzór pasuje, 1 = idealnie
r2 = 1 - np.sum(resid**2) / np.sum((Q_data - Q_data.mean()) ** 2)

# numer pomiaru z największym błędem
i_max = np.argmax(np.abs(resid))

print("\n" + "=" * 65)
print("2. JAKOŚĆ DOPASOWANIA")
print("=" * 65)
print(f"{'t [h]':>6} {'Q_pom':>8} {'Q_mod':>8} {'reszta':>8}")
for ti, qi, qh, r in zip(t_data, Q_data, Q_hat, resid):
    print(f"{ti:6.1f} {qi:8.2f} {qh:8.2f} {r:8.2f}")
print(f"RMSE = {rmse:.4f} m3/s")
print(f"R^2  = {r2:.6f}")
print(f"Największy błąd bezwzględny: |{resid[i_max]:.4f}| m3/s "
      f"w t = {t_data[i_max]} h")


# 3. SZCZYT FALI I CZAS ALARMU

# szukamy najwyższego punktu fali między 0 a 20 h
# scipy szuka tylko minimum, więc szukamy minimum z -Q (to to samo miejsce)
def minus_Q(t):
    return -Q(t)   # fala odwrócona do góry nogami, szczyt staje się dołkiem


res_peak = minimize_scalar(minus_Q, bounds=(0, 20), method="bounded",
                           options={"xatol": 1e-10})
t_max = res_peak.x   # kiedy jest szczyt [h]
Q_max = Q(t_max)     # ile wtedy płynie [m3/s]

# to samo ze wzoru, dla sprawdzenia:
# pochodna Q'(t) = 0 wychodzi dla t = alpha/beta
t_max_analit = alpha_opt / beta_opt

print("\n" + "=" * 65)
print("3. KULMINACJA I STAN ALARMOWY")
print("=" * 65)
print(f"t_max (numerycznie)     = {t_max:.6f} h")
print(f"t_max (alpha*/beta*)    = {t_max_analit:.6f} h")
print(f"różnica                 = {abs(t_max - t_max_analit):.2e} h")
print(f"Q_max                   = {Q_max:.4f} m3/s")


# g(t) = 0 tam, gdzie Q(t) = 35, czyli tam gdzie fala przecina próg alarmu
def g(t):
    return Q(t) - Q_ALARM


# fala przecina próg 2 razy, więc szukamy osobno:
t_start = brentq(g, 1e-9, t_max)   # przed szczytem -> początek alarmu
t_end = brentq(g, t_max, 20.0)     # po szczycie -> koniec alarmu
dt = t_end - t_start               # ile trwa alarm [h]
print(f"t_start (Q = {Q_ALARM})     = {t_start:.4f} h")
print(f"t_koniec (Q = {Q_ALARM})    = {t_end:.4f} h")
print(f"Czas trwania zagrożenia = {dt:.4f} h  (~{int(dt)} h {round((dt % 1) * 60)} min)")



# WYKRES

tt = np.linspace(0, 20, 500)
fig, ax = plt.subplots(figsize=(10, 5.5))

ax.fill_between(tt, Q_ALARM, Q(tt), where=Q(tt) >= Q_ALARM,
                color="tab:red", alpha=0.15, label="stan alarmowy")
ax.plot(tt, Q(tt), color="tab:blue", lw=2, label="model (MNK, SLSQP)")
ax.scatter(t_data, Q_data, color="black", zorder=5, label="pomiary")
ax.axhline(Q_ALARM, color="tab:red", ls="--", lw=1, label=r"$Q_{alarm}$")
ax.axhline(Q0, color="gray", ls=":", lw=1, label=r"$Q_0$")
ax.plot(t_max, Q_max, "v", color="tab:orange", ms=10,
        label=f"kulminacja: t={t_max:.2f} h, Q={Q_max:.1f}")
for tx in (t_start, t_end):
    ax.axvline(tx, color="tab:red", ls=":", lw=1)
ax.set_xlabel("t [h]")
ax.set_ylabel(r"Q [m$^3$/s]")
ax.set_title(rf"Fala wezbraniowa: A={A_opt:.3f}, $\alpha$={alpha_opt:.3f}, "
             rf"$\beta$={beta_opt:.3f}, $R^2$={r2:.4f}")
ax.grid(alpha=0.3)
ax.legend()
plt.tight_layout()
plt.savefig("fala_wezbraniowa.png", dpi=150)
plt.show()
