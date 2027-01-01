# Notatka — fala wezbraniowa (flood_wave.py)

---

# CZĘŚĆ 0. O CO CHODZI W PROJEKCIE

## Sytuacja

Na rzece spadła ulewa. Normalnie płynie 12 m³/s wody. Po ulewie woda przybiera, dochodzi do szczytu i potem powoli opada z powrotem do 12. To jest **fala wezbraniowa**.

Mamy **11 pomiarów**: w różnych chwilach po ulewie zmierzono, ile wody płynie.

## Na jakie pytania odpowiada program

1. **Jaki wzór opisuje tę falę?** Wzór jest dany, ale ma 3 nieznane liczby (A, α, β). Trzeba je znaleźć tak, żeby wzór pasował do pomiarów.
2. **Jak dobrze ten wzór pasuje?** Trzeba to zmierzyć liczbami (RMSE, R²).
3. **Kiedy jest szczyt fali i ile wtedy płynie?**
4. **Jak długo trwa stan alarmowy** (przepływ powyżej 35 m³/s)?

## Po co wzór, skoro mamy pomiary?

Pomiary są tylko w 11 chwilach. Nie wiemy, co było pomiędzy, np. dokładnie kiedy był szczyt albo dokładnie kiedy woda przekroczyła 35. Wzór daje wartość **w każdej chwili**, więc możemy to policzyć.

## DLACZEGO WSZYSTKO JEST POTRZEBNE – ŁAŃCUCH

Cel zadania: **kiedy jest szczyt** i **ile trwa alarm**.

Idziemy od końca, co do czego jest potrzebne:

1. Żeby policzyć szczyt i alarm → potrzebuję znać przepływ **w każdej chwili**, nie tylko w 11 pomiarach.
2. Żeby znać przepływ w każdej chwili → potrzebuję **wzoru** Q(t).
3. Wzór ma 3 nieznane liczby A, α, β. **Bez nich wzór nic nie liczy** – to jak przepis bez ilości składników. Q(4) = 12 + **?** · 4^**?** · e^(−**?**·4) – nie da się policzyć.
4. Więc muszę **znaleźć A, α, β**. Ale jakie? Takie, żeby wzór dawał to, co zmierzono → **najlepiej pasujące do pomiarów**.
5. Żeby wiedzieć, które pasują najlepiej → potrzebuję **miary błędu J**.
6. Żeby komputer sam znalazł A, α, β z najmniejszym J → **minimize**.
7. Żeby nie wybrał bezsensownych liczb → **granice i warunek 24 h**.
8. Żeby mieć pewność, że wynik dobry → **dwa starty**.
9. Zanim zaufam wzorowi → **sprawdzam, czy dobrze pasuje** (RMSE, R²). Jak by źle pasował, to szczyt i alarm z niego byłyby bzdurą.
10. Dopiero teraz z gotowego wzoru liczę **szczyt** i **alarm** – czyli odpowiedź na zadanie.

**Krótko:** A, α, β są potrzebne, bo bez nich nie ma wzoru, a bez wzoru nie policzysz szczytu ani alarmu.

## Plan programu (3 części)

| część | co robi | metoda |
|---|---|---|
| 1 | szuka A, α, β | MNK + optymalizacja SLSQP |
| 2 | sprawdza jak dobrze pasuje | RMSE, R², największy błąd |
| 3 | szczyt i alarm | minimize_scalar (Brent), wzór z pochodnej, brentq |
| + | wykres | matplotlib |

## Wynik końcowy (do zapamiętania)

- A = 11.157, α = 2.255, β = 0.4604
- J = 5.75, RMSE = 0.72 m³/s, R² = 0.9975
- szczyt: t = 4.90 h, Q = 54.08 m³/s
- alarm: od 2.13 h do 9.41 h, czyli **7 h 17 min**

---

# CZĘŚĆ 1. WZÓR (linie 1–13)

> **Po co nam to w projekcie:** wzór to podstawa wszystkiego. Pomiary mamy tylko w 11 chwilach, a szczyt i początek/koniec alarmu wypadają pomiędzy nimi. Wzór daje przepływ w **każdej** chwili, więc z niego policzymy szczyt i alarm.

Q(t) = Q0 + A · t^α · e^(−βt)

## Co znaczy każda litera

- **Q(t)** – ile wody płynie w chwili t [m³/s]
- **t** – czas od ulewy [h]
- **Q0** – przepływ normalny, przed ulewą = 12 (dane, nie szukamy)
- **A** – jak wysoka jest fala
- **α (alpha)** – jak szybko fala rośnie
- **β (beta)** – jak szybko fala opada

## Dlaczego wzór tak wygląda

- **Q0 +** – fala zaczyna się i kończy na normalnym poziomie 12
- **t^α** – rośnie z czasem → odpowiada za **narastanie** fali
- **e^(−βt)** – maleje z czasem do zera → odpowiada za **opadanie** fali
- **A ·** – skaluje, jak wysoko fala się podnosi

Mnożymy rosnące przez malejące:
- na początku wygrywa t^α → fala rośnie
- w pewnym momencie się równoważą → szczyt
- potem wygrywa e^(−βt) → fala opada
- funkcja wykładnicza maleje szybciej niż potęga rośnie → na końcu iloczyn → 0, więc Q wraca do Q0

Razem wychodzi "górka".

## Po co e^(−βt)?

Bez niego Q = Q0 + A · t^α rosłoby w nieskończoność – nie byłoby szczytu ani opadania. Wykładnicze opadanie pasuje do rzeczywistości: im więcej wody zostało w zlewni, tym szybciej spływa.

## Co trzeba zrobić

A, α, β nie znamy → trzeba je dobrać tak, żeby wzór pasował do pomiarów.

---

# CZĘŚĆ 2. BIBLIOTEKI (linie 15–17)

> **Po co nam to w projekcie:** sami musielibyśmy pisać metody szukania minimum i miejsc zerowych. Biblioteki dają je gotowe: minimize znajdzie A, α, β, minimize_scalar szczyt, brentq początek i koniec alarmu.

## Po co

Python sam nie ma gotowych metod numerycznych ani wykresów. Biblioteki to gotowe narzędzia.

- **numpy (np)** – liczenie na tablicach. Zamiast pętli liczymy wzór dla wszystkich 11 punktów naraz.
- **matplotlib.pyplot (plt)** – rysowanie wykresu.
- **scipy.optimize** – metody numeryczne:
  - `minimize` – szuka **minimum funkcji wielu zmiennych** → u nas: A, α, β z najmniejszym błędem
  - `minimize_scalar` – szuka **minimum funkcji jednej zmiennej** → u nas: szczyt fali
  - `brentq` – szuka **miejsca zerowego** → u nas: kiedy Q = 35

---

# CZĘŚĆ 3. DANE (linie 21–25)

> **Po co nam to w projekcie:** pomiary to jedyna informacja o prawdziwej fali. Do nich dopasowujemy wzór – bez nich nie da się znaleźć A, α, β. Q0 jest potrzebne we wzorze, a Q_ALARM do policzenia alarmu.

## Co jest

- `Q0 = 12` – przepływ normalny
- `Q_ALARM = 35` – próg alarmu
- `t_data` – 11 chwil pomiaru [h]: 0.5, 1, 2, 3, 4, 5, 6.5, 8, 10, 13, 16
- `Q_data` – 11 zmierzonych przepływów [m³/s]: 13.3, 19.5, 31.8, 46.7, 52.7, 53.5, 49.6, 42.8, 32.0, 21.1, 16.5

## Po co np.array

Zwykła lista w Pythonie nie umie liczyć na wszystkich elementach naraz.
`np.array` umie: np. `t_data ** 2` podnosi do kwadratu każdy element.
Dzięki temu wzór liczy się od razu dla wszystkich punktów, bez pętli.

---

# CZĘŚĆ 4. FUNKCJA model (linie 31–33)

> **Po co nam to w projekcie:** to wzór zapisany tak, żeby komputer mógł go liczyć dla **dowolnych** A, α, β. Potrzebne, bo przy szukaniu parametrów komputer próbuje setki różnych A, α, β i za każdym razem musi policzyć, co wychodzi ze wzoru.

## Po co

To jest wzór na falę zapisany w Pythonie. Podajesz t oraz A, α, β → dostajesz Q.
Będzie używana wiele razy: przy szukaniu parametrów, liczeniu błędów, szczytu, alarmu i wykresie.

## Co robi

- `t = np.asarray(t, dtype=float)` – zamienia t na tablicę liczb z przecinkiem. Dzięki temu można podać jedną liczbę, listę albo tablicę i zawsze zadziała.
- `return Q0 + A * t**alpha * np.exp(-beta * t)` – liczy wzór
  - `**` – potęga
  - `np.exp(x)` – e do potęgi x

## Na kartce: Q(4)

- 4^2.255 = 22.8
- e^(−0.4604 · 4) = e^(−1.84) = 0.159
- 11.157 · 22.8 · 0.159 = 40.3
- Q(4) = 12 + 40.3 = **52.3**
- pomiar = 52.7 → błąd = 0.4 → model prawie trafia

## Dlaczego "prawie trafia"

- pomiary mają błędy (przyrząd nie mierzy idealnie)
- wzór ma 3 parametry, punktów jest 11 → jedna gładka krzywa nie przejdzie dokładnie przez wszystkie
- chodzi o to, żeby krzywa była **najbliżej wszystkich punktów naraz**, a nie trafiała w każdy idealnie

---

# CZĘŚĆ 5. FUNKCJA J – SUMA BŁĘDÓW (linie 38–43)

> **Po co nam to w projekcie:** chcemy A, α, β, przy których wzór pasuje do pomiarów. Ale "pasuje" trzeba jakoś zmierzyć – J to ta miara. Bez J komputer nie wie, czy jeden zestaw A, α, β jest lepszy od drugiego, więc nie umiałby niczego znaleźć.

## Po co

Żeby znaleźć najlepsze A, α, β, komputer musi umieć **porównać** dwa zestawy parametrów i powiedzieć, który lepszy.
Do tego potrzebna jest **jedna liczba**, która mówi, jak bardzo wzór myli się względem pomiarów. To jest J.

## Wzór

J = suma (pomiar − model)² po wszystkich 11 punktach

## Krok po kroku

1. liczymy wzór w 11 chwilach pomiarów
2. odejmujemy od pomiarów → błąd w każdym punkcie (11 liczb)
3. podnosimy każdy błąd do kwadratu
4. sumujemy → jedna liczba

## Dlaczego kwadrat

- błędy +2 i −2 zsumowane dałyby 0, jakby było idealnie; po kwadracie: 4 + 4 = 8
- duże błędy karane mocniej (błąd 3 → 9, błąd 1 → 1), więc krzywa nie może mocno odjechać od żadnego punktu

## Dlaczego suma

Krzywa ma pasować do **wszystkich** punktów naraz. Suma bierze pod uwagę każdy pomiar i daje jedną ocenę całego wzoru.

## Nazwa

To jest **metoda najmniejszych kwadratów (MNK)** – szukamy parametrów, dla których suma kwadratów błędów jest najmniejsza.

## Co robi kod

- `A, alpha, beta = params` – minimize podaje parametry jako jeden wektor [A, α, β], rozdzielamy na 3 zmienne
- `np.sum(...)` – suma

## Na kartce: J dla wyniku

| t | pomiar | model | błąd | błąd² |
|---|---|---|---|---|
| 0.5 | 13.3 | 13.86 | −0.56 | 0.31 |
| 1 | 19.5 | 19.04 | 0.46 | 0.21 |
| 2 | 31.8 | 33.20 | −1.40 | 1.96 |
| 3 | 46.7 | 45.39 | 1.31 | 1.72 |
| 4 | 52.7 | 52.30 | 0.40 | 0.16 |
| 5 | 53.5 | 54.06 | −0.56 | 0.31 |
| 6.5 | 49.6 | 50.10 | −0.50 | 0.25 |
| 8 | 42.8 | 42.50 | 0.30 | 0.09 |
| 10 | 32.0 | 32.09 | −0.09 | 0.01 |
| 13 | 21.1 | 21.12 | −0.02 | 0.00 |
| 16 | 16.5 | 15.66 | 0.84 | 0.71 |

**J ≈ 5.75** (z zaokrąglonych liczb w tabelce wychodzi ok. 5.73)

---

# CZĘŚĆ 6. GRANICE – bounds (linie 46–48)

> **Po co nam to w projekcie:** komputer patrzy tylko na J – nie wie, co to rzeka. Mógłby znaleźć liczby z małym J, ale dające falę, która idzie w dół albo nigdy nie opada. Wtedy szczyt i alarm wyszłyby bez sensu. Granice pilnują, żeby fala była fizycznie możliwa.

## Po co

Komputer szukając najmniejszego J mógłby wybrać liczby, które dają **bez sensu kształt fali** (np. fala w dół albo fala, która nigdy nie opada). Granice mówią, w jakim zakresie wolno mu szukać każdego parametru.

## Granice

| parametr | od | do | dlaczego |
|---|---|---|---|
| A | 0.000001 | 1000 | A > 0 – fala ma iść w górę, nie w dół |
| α | 1.05 | 10 | α > 1 – fala startuje łagodnie (płasko), nie skokiem |
| β | 0.000001 | 5 | β > 0 – fala musi w końcu opaść (dla β = 0: e⁰ = 1, nic nie maleje) |

## Szczegóły

- zamiast 0 jest 0.000001 (1e-6), bo parametr ma być **większy** od 0, a nie równy
- zamiast 1 jest 1.05, żeby α było na pewno trochę większe od 1
- dlaczego α > 1: wtedy pochodna Q'(0) = 0, czyli krzywa startuje poziomo. Dla α ≤ 1 krzywa w t = 0 wystrzeliłaby pionowo w górę
- górne granice (1000, 10, 5) są "na zapas", żeby algorytm nie uciekał w kosmiczne liczby. Nie wpływają na wynik (wynik jest daleko od nich)

---

# CZĘŚĆ 7. WARUNEK 24 h – constraints (linie 56–64)

> **Po co nam to w projekcie:** to wymóg z treści zadania. Bez niego komputer mógłby wybrać parametry, przy których szczyt jest np. po 50 h – a to nie zgadza się z założeniem zadania.

## Po co

Warunek z zadania: **szczyt fali ma być w ciągu doby** (przed 24 h). Trzeba to przekazać komputerowi.

## Skąd wzór

Szczyt jest w chwili t = α/β (wychodzi z pochodnej, część 13). Więc:

- α / β ≤ 24 | mnożymy przez β (β > 0, znak się nie zmienia)
- α ≤ 24β | przenosimy α na prawą stronę
- **0 ≤ 24β − α**

Mnożymy przez β, żeby nie było dzielenia – β może być bliskie 0, a dzielenie przez prawie zero daje złe wyniki.

## Co robi kod

- `def warunek_24h(params)` – funkcja liczy 24β − α
- `constraints = [{"type": "ineq", "fun": warunek_24h}]`
  - `"type": "ineq"` – nierówność (inequality). W scipy znaczy: wynik funkcji ma być **≥ 0**
  - `"fun"` – która funkcja to liczy

## Dlaczego nie w bounds

bounds ogranicza **każdy parametr osobno** (np. α od 1.05 do 10). Ten warunek łączy **dwa parametry naraz** (α i β), więc musi być osobno.

## Na kartce

- 24 · 0.4604 − 2.255 = 11.05 − 2.255 = **8.80 ≥ 0** ✓
- szczyt w 4.90 h – dużo przed 24 h

---

# CZĘŚĆ 8. PUNKTY STARTOWE (linie 67–70)

> **Po co nam to w projekcie:** minimize musi od czegoś zacząć. A dwa różne starty są po to, żeby mieć pewność, że znalezione A, α, β to naprawdę najlepsze, a nie przypadkowe. Jeśli A, α, β byłyby złe, to szczyt i alarm też.

## Po co

minimize nie widzi od razu najlepszego wyniku. Startuje od jakichś liczb i krok po kroku je poprawia, aż J przestanie maleć.
To jest **metoda lokalna** – jak schodzenie z góry we mgle: zejdziesz do najbliższego dołka, ale nie wiesz, czy to najgłębszy.

Dlatego startujemy z **dwóch zupełnie różnych miejsc**. Jak z obu wyjdzie to samo → wynik nie zależy od startu → jest pewny.

## Starty

- start 1: A = 5, α = 2, β = 0.5
- start 2: A = 50, α = 4, β = 1.5

Liczby wybrane na oko – ważne, żeby były wyraźnie różne i mieściły się w granicach.

---

# CZĘŚĆ 9. SZUKANIE A, α, β – minimize (linie 75–86)

> **Po co nam to w projekcie:** tu wreszcie dostajemy liczby A, α, β. Bez nich wzór Q(t) = 12 + ? · t^? · e^(−?·t) nie da się policzyć, więc nie policzymy ani szczytu, ani alarmu. To jest najważniejszy krok – wszystko dalej z niego korzysta.

## Po co

To jest główna część programu – tu komputer znajduje najlepsze A, α, β.

## Co robi kod

- `results = {}` – pusty słownik na wyniki
- `for name, x0 in starts.items()` – pętla, 2 obroty: raz dla każdego startu
- `minimize(...)` – szuka A, α, β z najmniejszym J

## Argumenty minimize

| argument | co znaczy |
|---|---|
| J | co ma być jak najmniejsze |
| x0 | od jakich A, α, β zaczyna |
| method="SLSQP" | metoda szukania, która umie pilnować granic i warunków |
| bounds | granice dla każdego parametru |
| constraints | warunek 24 h |
| ftol = 1e-12 | kończy, gdy J zmienia się mniej niż o 0.000000000001 |
| maxiter = 1000 | maksymalnie 1000 kroków, awaryjny stop |

## Jak działa SLSQP

SLSQP = Sequential Least SQuares Programming.
W każdym kroku:
1. przybliża J parabolą (funkcja kwadratowa), a warunki prostymi
2. rozwiązuje ten prostszy problem
3. robi krok w tę stronę
4. powtarza, aż J przestanie maleć (ftol)

Gradient (kierunek spadku) liczy sam, numerycznie.

## Dlaczego numerycznie, a nie wzorem

α i β są w wykładniku → model jest **nieliniowy** względem parametrów → nie ma gotowego wzoru na A, α, β (jak w regresji liniowej). Trzeba szukać krok po kroku.

## Co jest w wyniku res

- `res.x` – znalezione [A, α, β]
- `res.fun` – J dla nich
- `res.success` – True = udało się
- `res.message` – opis słowny

## Pozostałe linie

- `results[name] = res` – zapisujemy wynik pod nazwą startu
- `A, a, b = res.x` – rozdzielamy na 3 zmienne, żeby łatwo wypisać
- `print(...)` – wypisuje wyniki i sprawdza warunek 24 h

## Na kartce: przed i po minimize

**Start 1** (A = 5, α = 2, β = 0.5):
- Q(4) = 12 + 5 · 4² · e^(−0.5·4)
- = 12 + 5 · 16 · e^(−2)
- = 12 + 80 · 0.135
- = **22.8** → błąd = 52.7 − 22.8 = 29.9
- J = **4492.6**
- warunek: 24 · 0.5 − 2 = 10 ✓

**Start 2** (A = 50, α = 4, β = 1.5):
- Q(4) = 12 + 50 · 4⁴ · e^(−1.5·4)
- = 12 + 50 · 256 · e^(−6)
- = 12 + 12800 · 0.00248
- = **43.7** → błąd = 52.7 − 43.7 = 9.0
- J = **3606.6**
- warunek: 24 · 1.5 − 4 = 32 ✓

**Po minimize** (z obu startów to samo):
- A = 11.157, α = 2.255, β = 0.4604
- Q(4) = **52.3** → błąd = 0.4
- J = **5.75**

Wniosek: z obu startów J spadło z tysięcy do 5.75 i wyszło to samo → wynik pewny.

---

# CZĘŚĆ 10. WYBÓR NAJLEPSZEGO (linie 88–95)

> **Po co nam to w projekcie:** mamy 2 wyniki z 2 startów, a do dalszych obliczeń potrzebny jest jeden zestaw A, α, β. Bierzemy ten z mniejszym błędem.

## Po co

Mamy 2 wyniki (z 2 startów). Trzeba wybrać lepszy. Lepszy = mniejsze J.
U nas oba są takie same, ale kod jest napisany ogólnie – gdyby wyszły różne, wybierze lepszy.

## Co robi kod

- `def wartosc_J(wynik): return wynik.fun` – wyciąga J z wyniku. Wynik to "paczka" z wieloma polami (.x, .fun, ...), a min musi wiedzieć, które porównać.
- `best = min(results.values(), key=wartosc_J)` – bierze wynik z mniejszym J (`key=` znaczy "porównuj według tego")
- `A_opt, alpha_opt, beta_opt = best.x` – **ostateczne parametry** (_opt = optymalne). Cała reszta programu używa tylko tych.

---

# CZĘŚĆ 11. GOTOWY WZÓR Q(t) (linie 99–100)

> **Po co nam to w projekcie:** od teraz mamy kompletny wzór fali. Z niego liczymy jakość dopasowania, szczyt, alarm i wykres.

## Po co

Żeby dalej nie podawać za każdym razem A, α, β. Q(t) to wzór z już wstawionymi najlepszymi parametrami – podajesz tylko t.

---

# CZĘŚĆ 12. JAKOŚĆ DOPASOWANIA (linie 105–127)

> **Po co nam to w projekcie:** szczyt i alarm liczymy ze wzoru, nie z pomiarów. Więc zanim im zaufamy, trzeba sprawdzić, czy wzór dobrze opisuje prawdziwą falę. Gdyby pasował źle, szczyt i alarm byłyby bzdurą. R² = 0.9975 i RMSE = 0.72 mówią: pasuje bardzo dobrze, można mu ufać.

## Po co

Znaleźliśmy najlepsze parametry, ale trzeba sprawdzić, **czy to jest dobre dopasowanie**. Najlepszy z możliwych nie musi znaczyć dobry. Do tego są liczby: RMSE, R², największy błąd.

## Przygotowanie

- `Q_hat = Q(t_data)` (linia 105) – co mówi wzór w chwilach pomiarów
- `resid = Q_data − Q_hat` (linia 106) – błąd (reszta) w każdym punkcie
  - reszta > 0 → model zaniża
  - reszta < 0 → model zawyża
- `n = len(Q_data)` (linia 107) – liczba pomiarów = 11

## RMSE – średni błąd (linia 110)

**Po co:** mówi, o ile **średnio** myli się model. Jest w tych samych jednostkach co Q (m³/s), więc łatwo sobie wyobrazić.

RMSE = √(J / n)

- √(5.75 / 11) = √0.523 = **0.72 m³/s**

Model myli się średnio o 0.72 m³/s, a fala ma wysokość ok. 54 → bardzo mało.

`np.sqrt` – pierwiastek

## R² – jak dobrze pasuje (linia 113)

**Po co:** mówi, jaką część zmienności danych wyjaśnia model. Porównuje nasz model z najgłupszym możliwym "modelem", który zawsze zgaduje średnią.

R² = 1 − J / SS_tot

- J – błąd naszego modelu
- SS_tot – błąd, gdybyśmy zawsze zgadywali średnią
- R² = 1 → idealnie
- R² = 0 → nie lepiej niż średnia

**Na kartce:**

Średnia pomiarów:
- 13.3 + 19.5 + 31.8 + 46.7 + 52.7 + 53.5 + 49.6 + 42.8 + 32.0 + 21.1 + 16.5 = 379.5
- 379.5 / 11 = **34.5**

SS_tot = suma (pomiar − średnia)²

| pomiar | pomiar − 34.5 | do kwadratu |
|---|---|---|
| 13.3 | −21.2 | 449.44 |
| 19.5 | −15.0 | 225.00 |
| 31.8 | −2.7 | 7.29 |
| 46.7 | 12.2 | 148.84 |
| 52.7 | 18.2 | 331.24 |
| 53.5 | 19.0 | 361.00 |
| 49.6 | 15.1 | 228.01 |
| 42.8 | 8.3 | 68.89 |
| 32.0 | −2.5 | 6.25 |
| 21.1 | −13.4 | 179.56 |
| 16.5 | −18.0 | 324.00 |

**SS_tot = 2329.5**

- R² = 1 − 5.75 / 2329.5 = 1 − 0.00247 = **0.9975**

Model wyjaśnia 99.75% zmienności danych → bardzo dobre dopasowanie.

`.mean()` – średnia

## Największy błąd (linia 116)

**Po co:** pokazuje, gdzie model myli się najbardziej.

- `np.abs(resid)` – wartość bezwzględna błędów (bez minusów)
- `np.argmax(...)` – **numer** (indeks) największego elementu, nie sama wartość

Wynik: **1.40 m³/s w t = 2 h** – na zboczu narastania fali, gdzie woda rośnie najszybciej.

## Wypisanie (linie 118–127)

Tabelka: t, pomiar, model, reszta. Potem RMSE, R², największy błąd.
`zip(...)` – przechodzi po kilku tablicach naraz.

---

# CZĘŚĆ 13. SZCZYT FALI – KULMINACJA (linie 134–153)

> **Po co nam to w projekcie:** to jest jedna z odpowiedzi na zadanie – kiedy będzie najwięcej wody i ile. Ze samych pomiarów nie wiadomo (najwyższy pomiar to 53.5 w t = 5, ale prawdziwy szczyt może być między pomiarami). Szczyt jest też potrzebny do następnego kroku – w nim dzielimy przedział przy szukaniu alarmu.

## Po co

Pytanie z zadania: kiedy jest szczyt i ile wtedy płynie. Liczymy **dwoma sposobami**, żeby jeden sprawdzał drugi.

## Sposób 1: numerycznie (linie 134–141)

scipy umie szukać tylko **minimum**. Szczyt to **maksimum**.
Trik: odwracamy falę do góry nogami (−Q) → szczyt staje się dołkiem → szukamy minimum z −Q. To jest to samo miejsce co maksimum Q.

- `def minus_Q(t): return -Q(t)` – odwrócona fala
- `minimize_scalar(minus_Q, bounds=(0, 20), method="bounded")`
  - szuka minimum funkcji jednej zmiennej (t)
  - na przedziale od 0 do 20 h
  - metoda Brenta: zawęża przedział złotym podziałem i dopasowuje parabolę, nie potrzebuje pochodnej
  - xatol = 1e-10 – dokładność
- `t_max = res_peak.x` – kiedy jest szczyt
- `Q_max = Q(t_max)` – ile wtedy płynie

## Sposób 2: ze wzoru, przez pochodną (linia 145)

W maksimum pochodna = 0.

- Q'(t) = A · [α · t^(α−1) · e^(−βt) − β · t^α · e^(−βt)]
- wyciągamy przed nawias: Q'(t) = A · t^(α−1) · e^(−βt) · (α − βt)
- A > 0, t^(α−1) > 0, e^(...) > 0 → Q' = 0 tylko gdy α − βt = 0
- **t = α / β**
- przed: α − βt > 0 → Q' > 0 → rośnie
- po: α − βt < 0 → Q' < 0 → maleje
- → to jest maksimum

## Na kartce

- t = 2.255 / 0.4604 = **4.90 h**
- 4.90^2.255 = 36.0
- e^(−0.4604 · 4.90) = e^(−2.255) = 0.105
- 11.157 · 36.0 · 0.105 = 42.1
- Q(4.90) = 12 + 42.1 = **54.1 m³/s**

## Porównanie (linie 150–153)

Oba sposoby dają 4.897572 h. Różnica = 0.0000000001 → numeryka zgadza się ze wzorem.

---

# CZĘŚĆ 14. STAN ALARMOWY (linie 157–167)

> **Po co nam to w projekcie:** druga odpowiedź na zadanie – od kiedy do kiedy jest zagrożenie i jak długo trwa. Z pomiarów widać tylko, że między t = 2 (31.8) a t = 3 (46.7) przekroczyło 35, ale nie dokładnie kiedy. Wzór i brentq dają dokładny moment.

## Po co

Pytanie z zadania: jak długo przepływ jest powyżej 35 m³/s. Trzeba znaleźć chwilę, kiedy fala przekracza 35 (początek) i kiedy spada poniżej 35 (koniec).

## Zamiana na miejsce zerowe

Szukamy t, dla którego Q(t) = 35.
To samo co: Q(t) − 35 = 0.

- `def g(t): return Q(t) - Q_ALARM` – g = 0 tam, gdzie fala przecina próg

Po co: metody numeryczne umieją szukać **miejsc zerowych**, więc zamieniamy równanie na szukanie zera.

## brentq

`brentq(g, a, b)` – szuka zera funkcji g na przedziale [a, b]
- **warunek:** g(a) i g(b) muszą mieć **różne znaki** (jeden < 0, drugi > 0). Funkcja ciągła, która zmienia znak, musi gdzieś przejść przez 0.
- łączy bisekcję (zawsze działa, ale wolna) z metodą siecznych (szybka)

## Dlaczego dwa razy

Fala przecina próg **2 razy** (w górę i w dół), a brentq znajduje tylko **1** zero. Dzielimy przedział w szczycie:
- od 0 do szczytu: g(0) = 12 − 35 < 0, g(szczyt) = 54 − 35 > 0 → **początek alarmu** (linia 162)
- od szczytu do 20: g(szczyt) > 0, g(20) < 0 → **koniec alarmu** (linia 163)

Na każdej połowie funkcja tylko rośnie albo tylko maleje → dokładnie jedno zero.

Zaczynamy od 0.000000001 (1e-9) zamiast 0, żeby nie liczyć potęgi dokładnie w zerze.

## Na kartce: początek alarmu (bisekcja – to samo, co robi brentq)

- Q(2) = 33.21 → mniej niż 35
- Q(3) = 45.39 → więcej → zero między 2 a 3
- Q(2.5) = 39.86 → więcej → między 2 a 2.5
- Q(2.25) = 36.65 → więcej → między 2 a 2.25
- program: **2.13 h**

## Na kartce: koniec alarmu

- Q(9) = 37.11 → więcej niż 35
- Q(10) = 32.09 → mniej → zero między 9 a 10
- Q(9.5) = 34.53 → mniej → między 9 a 9.5
- Q(9.25) = 35.80 → więcej → między 9.25 a 9.5
- program: **9.41 h**

## Czas alarmu (linia 164)

- 9.41 − 2.13 = **7.28 h**
- 0.28 · 60 = 17 min
- czyli **7 h 17 min**

---

# CZĘŚĆ 15. WYKRES (linie 173–194)

> **Po co nam to w projekcie:** żeby na oko pokazać, że model pasuje do pomiarów, i zobaczyć wszystkie wyniki naraz: szczyt, próg i czas alarmu.

## Po co

Żeby zobaczyć, jak model pasuje do pomiarów i gdzie jest szczyt i alarm.

## Co jest na wykresie

| element | funkcja | linia |
|---|---|---|
| 500 punktów od 0 do 20 (gładka krzywa) | `np.linspace(0, 20, 500)` | 173 |
| czerwone pole – czas alarmu | `fill_between` | 176 |
| niebieska linia – model | `plot` | 178 |
| czarne kropki – pomiary | `scatter` | 179 |
| czerwona przerywana – próg 35 | `axhline` | 180 |
| szara kropkowana – Q0 = 12 | `axhline` | 181 |
| pomarańczowy trójkąt – szczyt | `plot` | 182 |
| pionowe czerwone – początek i koniec alarmu | `axvline` | 185 |
| zapis do pliku png | `savefig` | 193 |

---

# CZĘŚĆ 16. CO POWIEDZIEĆ

1. **Problem.** Mam 11 pomiarów przepływu rzeki po ulewie. Przepływ rośnie od poziomu bazowego Q0 = 12 m³/s, osiąga szczyt i opada. Chcę wyznaczyć parametry fali, kulminację i czas trwania stanu alarmowego powyżej 35 m³/s.
2. **Model.** Q(t) = Q0 + A·t^α·e^(−βt). Człon t^α odpowiada za narastanie, e^(−βt) za opadanie. Wykładnicza maleje szybciej niż rośnie potęga, więc fala wraca do Q0.
3. **Estymacja.** Parametry wyznaczam metodą najmniejszych kwadratów – minimalizuję sumę kwadratów reszt J. Model jest nieliniowy względem α i β, więc stosuję optymalizację numeryczną SLSQP, która uwzględnia ograniczenia.
4. **Ograniczenia.** A > 0 – fala w górę; α > 1 – łagodny start; β > 0 – fala opada. Kulminacja w ciągu doby: α/β ≤ 24, zapisane jako 24β − α ≥ 0, żeby nie dzielić.
5. **Weryfikacja.** SLSQP to metoda lokalna, więc uruchomiłem ją z dwóch różnych startów. Oba dały ten sam wynik: A = 11.157, α = 2.255, β = 0.460, J = 5.75.
6. **Jakość.** RMSE = 0.72 m³/s, R² = 0.9975 – model wyjaśnia 99.75% zmienności. Największy błąd 1.40 m³/s w t = 2 h.
7. **Kulminacja.** Numerycznie, minimalizując −Q metodą Brenta, i analitycznie z Q'(t) = 0, co daje t = α/β. Zgodne: 4.90 h, 54.08 m³/s.
8. **Alarm.** Miejsca zerowe g(t) = Q(t) − 35 metodą brentq, na dwóch przedziałach podzielonych w szczycie. Alarm od 2.13 h do 9.41 h, czyli 7 h 17 min.

---

# CZĘŚĆ 17. PYTANIA I ODPOWIEDZI

- **Po co szukamy A, α, β?** Bez nich wzór nic nie liczy, a bez wzoru nie policzymy szczytu ani alarmu (pomiary są tylko w 11 chwilach).
- **Po co wzór, skoro są pomiary?** Pomiary są tylko w 11 chwilach, wzór daje wartość w każdej chwili – można policzyć dokładny szczyt i alarm.
- **Czemu nie regresja liniowa?** α i β są w wykładniku → model nieliniowy, nie ma gotowego wzoru na parametry.
- **Czemu dwa starty?** SLSQP jest metodą lokalną, ten sam wynik z obu → wynik nie zależy od startu.
- **Czemu kwadraty w J?** Żeby błędy się nie znosiły i duże były karane mocniej.
- **Czemu suma w J?** Żeby jedna liczba oceniała cały wzór i dało się porównać zestawy parametrów.
- **Czemu e^(−βt)?** Bez niego fala rosłaby w nieskończoność; woda po deszczu opada wykładniczo.
- **Czemu α > 1?** Q'(0) = 0, fala startuje łagodnie.
- **Czemu warunek 24 h w constraints, a nie w bounds?** Łączy dwa parametry naraz, bounds działa na każdy osobno.
- **Czemu szukamy minimum z −Q?** scipy umie tylko minimum; minimum z −Q to maksimum z Q.
- **Czemu szczyt liczony dwa razy?** Dla kontroli – numeryka zgadza się ze wzorem.
- **Czemu brentq dwa razy?** Dwa przecięcia progu, brentq znajduje jedno na przedziale ze zmianą znaku.
- **Czemu model nie trafia idealnie?** Pomiary mają błędy, a 3 parametry nie dadzą krzywej przez 11 punktów. MNK szuka krzywej najbliżej wszystkich punktów naraz.
- **Co to RMSE?** Średni błąd modelu w m³/s.
- **Co to R²?** Jaką część zmienności danych wyjaśnia model; 1 = idealnie, 0 = jak średnia.
