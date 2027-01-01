# Data Analysis and Numerical Methods

Two university projects in Python: fitting a flood model to river measurements, and comparing interpolation methods.

**Stack:** Python, NumPy, SciPy, Matplotlib

## Flood wave model (`flood_wave.py`)

Fits a curve to 11 river flow measurements taken after heavy rain, then uses it to find the flood peak and how long the river stays above the alarm level.

![Measurements and the fitted flood curve](docs/flood-wave.png)

| Result | Value |
| --- | --- |
| Peak flow | 54.1 m³/s, 4.9 h after the rain |
| Time above the 35 m³/s alarm level | 7 h 17 min |
| Fit quality | R² = 0.9975, RMSE = 0.72 m³/s |

Methods: least squares with SLSQP from two starting points, bounded minimisation to find the peak, and Brent's method for the alarm times. Detailed notes in Polish are in `flood_wave_notes_pl.md`.

## Polynomial interpolation (`interpolation.py`)

Implements the Lagrange, Newton and Neville methods from scratch, plots them together and checks the Neville result against SciPy.

![Three interpolation methods giving the same curve](docs/interpolation.png)

## Run it

```bash
git clone https://github.com/Styneek/Analiza-danych-i-metody-numeryczne.git
cd Analiza-danych-i-metody-numeryczne
pip install -r requirements.txt
python flood_wave.py
python interpolation.py
```
