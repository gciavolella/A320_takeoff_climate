import numpy as np
import matplotlib.pyplot as plt
from openap.thrust import Thrust
import pandas as pd
import os

os.makedirs("Figure/2", exist_ok=True)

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

# New parameters
MTOM = 78000 # maximum take-off mass in kg
airborne = 0
Temp = np.arange(15, 51, 1)

######################
# Function definition
######################

# Equation for air density
def rho(Temp):
    P = 101325 # Pa
    R_specific = 287.0500676 # specific gas constant (from Wikipedia)
    T_kelvin = Temp + 273.15
    
    rho = P / ( R_specific * T_kelvin )
    
    return rho

## Equation for acceleration a and TODR (from Gratton)
def acceleration(rho, V, S, Cd0, k, CL, T, mu, m, g) : 
    
    D = 1/2 * rho * V**2 * S * (Cd0 + k * CL**2) # Cd = Cd0 + k CL**2  Drag Coefficient
    L = 1/2 * rho * V**2 * S * CL
    W = m * g
    
    a= ( T - D + mu * L - W * mu )/ m
    
    return a

def TODR(m, g, rho, S, CL, T, airborne):
    dV = 1 # incremental truespeed value of 1 m/s
    V_LW = np.sqrt(2 * m * g / (rho * S * CL))   # velocity V_TAS for L = W

    V = 0
    x = 0
    while V + dV < V_LW:
        V_mid = V + dV/2  # mean velocity
        a = acceleration(rho, V_mid, S, Cd0, k, CL, T, mu, m, g)
        x = x + V_mid * dV / a               
        V = V + dV
        
    dV_last = V_LW - V
    V_mid = V + dV_last/2
    a = acceleration(rho, V_mid, S, Cd0, k, CL, T, mu, m, g)
    x = x + V_mid * dV_last / a

    return 1.15 * (x + airborne)  # TODR is 115% of the calculated take-off distance

######################
# Calculations
######################

TODR_MTOM = np.array([TODR(MTOM, g, rho(t), S, CL_optimal, 
                           T_optimal, airborne) for t in Temp])

######################
# Plot and Table
######################

# Create a table
df = pd.DataFrame({"Temperature": Temp, "TODR for MTOM": TODR_MTOM})
df.to_excel("Figure/2/2_table.xlsx", index=False, float_format="%.2f")

fig, axes = plt.subplots(1, 1)
plt.plot(Temp, TODR_MTOM,'b')
axes.set_xlabel("Temperature [°C]")
axes.set_ylabel("TODR [m]")
axes.set_title(f"For optimal $C_L$ and MTOM = $78000$")
plt.tight_layout()
plt.grid()  
plt.savefig("Figure/2/2_TODR_MTOM-Temp.png", dpi=200)






