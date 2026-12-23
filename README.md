# A320 take-off distance and climate change at Ajaccio airport

Physics-based model of the take-off distance required (TODR) of an Airbus A320, calibrated on manufacturer data and applied to 53 years of weather observations at Ajaccio airport (LFKJ, Corsica) to estimate the effect of temperature and wind changes on take-off operations.

The model and the calibration procedure follow Williams et al. and Gratton et al. (see References).

## Contents

| File | Description |
|---|---|
| `Report.pdf` | Methods, results and discussion |
| `Presentation.pdf` | Slides presenting the work |
| `1_lift_coeff.py` | Calibration of the lift coefficient |
| `2_TODR_temp.py` | TODR as a function of temperature |
| `3_headwind.py` | TODR as a function of temperature and headwind |
| `4_historical_data_temperature.py` | Temperature trends at Ajaccio |
| `4_historical_data_HW.py` | Headwind trends at Ajaccio |
| `5_TODR_with_data.py` | Daily TODR from historical data |
| `data_LFKJ.csv.zip` | Half-hourly METAR observations at Ajaccio, 1973-2025 (zipped file) |

## Model

The aircraft acceleration during the ground run is

$$ a = \frac{T - D - \mu (W - L)}{m} $$

with lift and drag
```math
L = \tfrac{1}{2}\rho V^2 S\, C_L, \qquad D = \tfrac{1}{2}\rho V^2 S\,\left(C_{D0} + k\, C_L^2\right),
```

rolling friction coefficient $\mu = 0.02$, and thrust $T$ from the OpenAP model (A320, V2500-A1 engines). The ground distance is integrated in velocity steps of 1 m/s up to the lift-off speed

```math
v_{LW} = \sqrt{\frac{2\,m\,g}{\rho\, S\, C_L}}.
```

A 15% safety margin is applied. Air density is computed from temperature with the ideal gas law; headwind changes the airspeed used for lift and drag and the ground speed at lift-off.

## Analyses and main results

1. **Calibration of $C_L$.** The lift coefficient is calibrated by minimising the root-mean-square difference with the manufacturer TODR at eight take-off masses. With the thrust evaluated at the three OpenAP take-off speeds,  $C_{L,opt} = 1.70 \pm 0.08$. Thrust and $C_L$ compensate each other, so $C_L$ is an effective parameter tied to the thrust model.
2. **Temperature.** At the maximum take-off mass (78,000 kg), TODR increases almost linearly with temperature, by about 7 m per °C (2042 m at 15 °C, 2290 m at 50 °C).
3. **Temperature and headwind.** TODR changes by about 26 m per knot of headwind: one knot compensates about 4 °C of warming. At 15 °C, a 15 kn headwind reduces TODR by about 18% and a 15 kn tailwind increases it by about 20%.
4. **Historical data at Ajaccio.** The mean daily temperature increases by about 0.4 °C per decade over 1973-2025 (from 15.15 °C in 1973-1999 to 16.19 °C in 2000-2025). No significant trend is found in the headwind component.
5. **Operational impact.** The mean daily TODR increases by about 7 m between the two periods. Assuming take-off towards the headwind, no day exceeds the runway length (2407 m), and the 99th percentile is about 400 m below it. With a fixed runway direction, the runway is exceeded on 0.06% of days in 1973-1999 and 0.02% in 2000-2025.

Details, figures and limitations are in `Report.pdf`.

## How to run

Requires Python 3 and the packages in `requirements.txt`:

```
pip install -r requirements.txt
```
Unzip the data first: unzip data_LFKJ.csv.zip. The, run the scripts from the repository folder, in order:

```
python 1_lift_coeff.py
python 2_TODR_temp.py
python 3_headwind.py
python 4_historical_data_temperature.py
python 4_historical_data_HW.py
python 5_TODR_with_data.py
```

Figures are saved in `Figure/`. Results depend on the OpenAP version, since the thrust model changes between versions; the values above were obtained with OpenAP 2.6.2.

## Data

Weather observations at Ajaccio Napoleon Bonaparte airport (ICAO: LFKJ) from the Iowa Environmental Mesonet (IEM) ASOS/METAR archive, https://mesonet.agron.iastate.edu/request/download.phtml, downloaded in November 2026. Columns: station, time (UTC), temperature (°C), wind direction (degrees), wind speed (knots). Missing values are marked `M`. The year 1989 is excluded from the analysis because of extended missing data.

## References

- Williams, J.; Williams, P.D.; Guerrini, F.; Venturini, M. Quantifying the Effects of Climate Change on Aircraft Take-Off Performance at European Airports. Aerospace 2025, 12, 165. https://doi.org/10.3390/aerospace12030165
- Gratton, G., Padhra, A., Rapsomanikis, S. and Williams, P. D. (2020) The impacts of climate change on Greek airports. Climatic Change. doi: https://doi.org/10.1007/s10584-019-02634-z 

## Author

Giorgia Ciavolella
