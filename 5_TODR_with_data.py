import numpy as np
import matplotlib.pyplot as plt
from openap.thrust import Thrust
import pandas as pd
import os

os.makedirs("Figure/5", exist_ok=True)

###############################
# Data from the Ajaccio airport
###############################

# Open the data file registering M values as NaN and "valid" column as data
df = pd.read_csv("data_LFKJ.csv", na_values="M", parse_dates=["valid"])

######################
# Aircraft
######################

thr_a320 = Thrust(ac="A320", eng="V2500-A1")

######################
# Parameters
######################

# from 1_lift_coeff
CL_optimal = 1.70 
V_optimal = 85.3/0.5144 # in knots
T_optimal = thr_a320.takeoff(tas=V_optimal, alt=0)

S = 124 # m^2 - wing reference area
mu = 0.02 # rolling friction coefficient (from Gratton)
g = 9.81 # m/s^2 - gravital acceleration
Cd01 = 0.018 
gear = 0.017
Cd0 = Cd01 + gear
k = 0.039 # Lift-induced Coefficient

MTOM = 78000 # maximum take-off mass in kg
airborne = 0

######################
# Function definition
######################

def rho(Temp):
    P = 101325 # Pa
    R_specific = 287.0500676 # specific gas constant (from Wikipedia)
    T_kelvin = Temp + 273.15
    
    rho = P / ( R_specific * T_kelvin )
    
    return rho

## Equation for acceleration a and TODR (from Gratton)
def acceleration(rho, V, S, Cd0, k, CL, T, mu, m, g, vwind) : 
    
    D = 1/2 * rho * (V + vwind)**2 * S * (Cd0 + k * CL**2) # Cd = Cd0 + k CL**2  
                                                           # Drag Coefficient
    L = 1/2 * rho * (V + vwind)**2 * S * CL
    W = m * g
    
    a= ( T - D + mu * L - W * mu )/ m
    
    return a

def TODR(m, g, rho, S, CL, T, airborne, vwind):
    dV = 1 # incremental truespeed value of 1 m/s
  
    V_LW = np.sqrt(2 * m * g / (rho * S * CL)) - vwind  
    
    
    V = 0 
    x = 0
    while V + dV < V_LW:
        V_mid = V + dV/2  # mean velocity
        a = acceleration(rho, V_mid, S, Cd0, k, CL, T, mu, m, g, vwind)
                      
        x = x + V_mid * dV / a               
        V = V + dV
        
    dV_last = V_LW - V
    V_mid = V + dV_last/2
    a = acceleration(rho, V_mid, S, Cd0, k, CL, T, mu, m, g, vwind)
                  
    x = x + V_mid * dV_last / a

    return 1.15 * (x + airborne)  # TODR is 115% of the calculated take-off distance

######################
# Calculations
######################

# headwind component on the runway (as in 4), in m/s
HW_runway = np.where(df["drct"].between(110, 290),
              df["sknt"] * np.cos(np.deg2rad(df["drct"] - 200)),
              df["sknt"] * np.cos(np.deg2rad(df["drct"] - 20)))
df["HW_runway"] = HW_runway * 0.5144

"""
# For a fixed runway at 20°, replace the computation of HW_runway above with:
df["HW_runway_fixed"] = df["sknt"] * np.cos(np.deg2rad(df["drct"] - 20)) * 0.5144
"""

# daily values
daily = pd.DataFrame({
    "T": df.set_index("valid")["tmpc"].resample("D").mean(),
    "HW": df.set_index("valid")["HW_runway"].resample("D").mean()
}).dropna()   # keep only days where both values exist

daily["TODR"] = [TODR(MTOM, g, rho(t), S, CL_optimal, T_optimal, airborne, hw)
                 for t, hw in zip(daily["T"], daily["HW"])]

######################
# Operational impacts
######################

P1 = daily[(daily.index.year <= 1999) & (daily.index.year != 1989)]
P2 = daily[daily.index.year >= 2000]

runway_length = 2407   # m, Ajaccio runway length

# historical 99th percentile TODR 
p99_P1 = np.percentile(P1["TODR"], 99)
p99_P2 = np.percentile(P2["TODR"], 99)

# exceedance probabilities of the available runway
exc_P1 = (P1["TODR"] > runway_length).mean()
exc_P2 = (P2["TODR"] > runway_length).mean()
print(exc_P1); print(exc_P2)

# Shift of the mean daily TODR between the two periods,
# to compare with the TODR sensitivity to temperature found in 2 (~7 m per °C)
mean_shift = P2["TODR"].mean() - P1["TODR"].mean()
print(f"Mean TODR shift 2000-2025 vs 1973-1999: {mean_shift:.2f} m")


######################
# Plot
######################

fig, ax = plt.subplots()
ax.hist(P1["TODR"], bins=50, density=True, alpha=0.5, color="green", label="1973-1999")
ax.hist(P2["TODR"], bins=50, density=True, alpha=0.5, color="orange", label="2000-2025")

ax.axvline(p99_P1, color="green", linestyle="--", label=f"99th percentile 1973-1999: {p99_P1:.0f} m")
ax.axvline(p99_P2, color="orange", linestyle="--", label=f"99th percentile 2000-2025: {p99_P2:.0f} m")
ax.axvline(runway_length, color="black", label=f"Runway length: {runway_length} m")

ax.set_xlabel("TODR [m]")
ax.set_ylabel("Density")
ax.legend(fontsize=8)
plt.savefig("Figure/5/5_TODR_distribution_P1_P2.png", dpi=200)


