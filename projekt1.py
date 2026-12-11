import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import lagrange

x_nodes = np.array([-1.0, 0.0, 1.0, 2.0])
y_nodes = np.array([0.0, 1.0, 2.0, 9.0])

def lagrange_value(x_nodes, y_nodes, x):
    x_nodes = np.asarray(x_nodes, dtype=float)
    y_nodes = np.asarray(y_nodes, dtype=float)
    x = np.asarray(x, dtype=float)

    result = np.zeros_like(x, dtype=float)  # suma kawałków, start = 0
    n = len(x_nodes)                        # liczba punktów

    for i in range(n):                      # i = numer kawałka
        basis = np.ones_like(x, dtype=float)  # kawałek, start = 1

        for k in range(n):                  # k = cudzy punkt
            if k != i:                      # pomiń siebie
                # jeden ułamek: (x - xk) / (xi - xk)
                basis *= (x - x_nodes[k]) / (x_nodes[i] - x_nodes[k])

        result += y_nodes[i] * basis        # yi * kawałek, dodaj do sumy

    return result                           # suma kawałków = wynik

def newton_coefficients(x_nodes, y_nodes):
    # NEWTON - tabelka ilorazów różnicowych, zwraca c-ki
    # wzór Newtona: P(x) = c0 + c1(x-x0) + c2(x-x0)(x-x1) + c3(x-x0)(x-x1)(x-x2)
    # komórka tabelki = (dolna - górna) / (x_dolny - x_górny)
    # c-ki = pierwsza liczba z każdej kolumny

    x_nodes = np.asarray(x_nodes, dtype=float)
    coef = np.asarray(y_nodes, dtype=float).copy()  # kolumna 0 = y-ki
    n = len(x_nodes)                                # liczba punktów

    for j in range(1, n):                           # j = numer kolumny (1, 2, 3)
        # cała kolumna naraz, element po elemencie
        # wycinek [a:b] = elementy od a do b, bez b
        coef[j:n] = (
            coef[j:n] - coef[j - 1:n - 1]           # licznik: dolne - górne
        ) / (
            x_nodes[j:n] - x_nodes[0:n - j]         # mianownik: x_dolny - x_górny (o j wierszy wyżej)
        )
        # wynik nadpisuje listę -> na początku zostają c-ki

    return coef                                     # [c0, c1, c2, c3]

def newton_value(x_nodes, coef, x):
    # NEWTON - podstawienie x do wzoru (sposób Hornera)
    # wzór z wyciągniętymi nawiasami:
    #   P(x) = c0 + (x-x0) * [ c1 + (x-x1) * [ c2 + (x-x2) * c3 ] ]
    # liczymy od środka nawiasu na zewnątrz

    # zamiana na liczby (działa dla jednego x i dla wielu naraz)
    x_nodes = np.asarray(x_nodes, dtype=float)
    coef = np.asarray(coef, dtype=float)
    x = np.asarray(x, dtype=float)

    result = np.zeros_like(x, dtype=float) + coef[-1]   # start: ostatnie c (coef[-1] = c3)

    # range(start, stop, krok) -> od przedostatniego c w dół do 0: k = 2, 1, 0
    for k in range(len(coef) - 2, -1, -1):
        result = coef[k] + (x - x_nodes[k]) * result    # ck + (x - xk) * to, co w środku

    return result                                       # wartość wielomianu w x

def neville_value(x_nodes, y_nodes, x):
    # NEVILLE - od razu wynik dla konkretnego x (bez c-ków i bez wzoru wielomianu)
    # T[i, j] = komórka tabelki: i = wiersz (punkt), j = kolumna
    # komórka = [ (x - x_górny) * dolna - (x - x_dolny) * górna ] / (x_dolny - x_górny)
    #   dolna = T[i, j-1]     (ten sam wiersz, kolumna w lewo)
    #   górna = T[i-1, j-1]   (wiersz wyżej, kolumna w lewo)
    #   x_dolny = x_nodes[i]   (x z wiersza nowej komórki)
    #   x_górny = x_nodes[i-j] (x o j wierszy wyżej)
    # wynik = prawy dolny róg tabelki

    # zamiana na liczby
    x_nodes = np.asarray(x_nodes, dtype=float)
    y_nodes = np.asarray(y_nodes, dtype=float)
    x = np.asarray(x, dtype=float)

    n = len(x_nodes)                        # liczba punktów

    T = np.zeros((n, n), dtype=float)       # pusta tabelka n x n (same zera)

    for i in range(n):                      # kolumna 0 = y-ki
        T[i, 0] = y_nodes[i]

    for j in range(1, n):                   # j = numer kolumny (1, 2, 3)
        for i in range(j, n):               # i = wiersz, od j w dół (tabelka to trójkąt)
            T[i, j] = (
                (x - x_nodes[i - j]) * T[i, j - 1]      # (x - x_górny) * dolna
                - (x - x_nodes[i]) * T[i - 1, j - 1]    # - (x - x_dolny) * górna
            ) / (x_nodes[i] - x_nodes[i - j])           # / (x_dolny - x_górny)

    return T[n - 1, n - 1]                  # prawy dolny róg = wynik


x_test = 0.5
y_neville = neville_value(x_nodes, y_nodes, x_test)

p_scipy = lagrange(x_nodes, y_nodes)  
y_scipy = p_scipy(x_test)

print(f"Wynik Neville'a dla x={x_test}: {y_neville}")
print(f"Wynik SciPy dla x={x_test}: {y_scipy}")
print("Czy wyniki są zgodne?", np.isclose(y_neville, y_scipy))

x_plot = np.linspace(-1.25, 2.25, 500)

y_lagrange_plot = lagrange_value(x_nodes, y_nodes, x_plot)
coef = newton_coefficients(x_nodes, y_nodes)
y_newton_plot = newton_value(x_nodes, coef, x_plot)
y_neville_plot = [neville_value(x_nodes, y_nodes, xi) for xi in x_plot]

plt.plot(x_plot, y_lagrange_plot, label="Lagrange", color="blue", linewidth=6, alpha=0.3)
plt.plot(x_plot, y_newton_plot, "--", label="Newton", color="orange", linewidth=3)
plt.plot(x_plot, y_neville_plot, ":", label="Neville (Twój)", color="black", linewidth=2)
plt.scatter(x_nodes, y_nodes, color="red", zorder=3, label="Węzły")
plt.xlabel("x")
plt.ylabel("P(x)")
plt.title("Porównanie metod interpolacji")
plt.grid(True)
plt.legend()
plt.show()