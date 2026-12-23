import numpy as np
import matplotlib.pyplot as plt
from openap.thrust import Thrust
import pandas as pd
import os

os.makedirs("Figure/3", exist_ok=True)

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
Temp = np.arange(15, 51, 1)

# New parameters
V_HW = np.arange(-20, 21, 1) * 0.5144 # in m/s 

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
    
    D = 1/2 * rho * (V + vwind)**2 * S * (Cd0 + k * CL**2) # Cd = Cd0 + k CL**2  Drag Coefficient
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

TODR_temp_HW = np.zeros((len(Temp), len(V_HW)))
for t in range(len(Temp)):
    TODR_temp_HW[t,:] = np.array([TODR(MTOM, g, rho(Temp[t]), S, CL_optimal, 
                            T_optimal, airborne, vwind) for vwind in V_HW])

######################
# Plot
######################

# For plot  and table we take again V_HW in knots
V_HW = V_HW/0.5144

# Create a table
df = pd.DataFrame(TODR_temp_HW[::5,::5], index=Temp[::5], columns=V_HW[::5])
df.index.name = "Temperature [°C] / Headwind speed [kn]"
df.to_excel("Figure/3/3_table.xlsx", float_format="%.2f")

# Plot a surface 3D
X, Y = np.meshgrid(Temp, V_HW, indexing="ij")
Z = TODR_temp_HW


fig, ax = plt.subplots(subplot_kw={"projection": "3d"})
surf = ax.plot_surface(X, Y, Z, cmap="coolwarm",
                       linewidth=0, antialiased=False)
ax.set_xlabel('Temperature [°C]')
ax.set_ylabel('Headwind speed [kn]')
ax.set_zlabel('TODR [m]')
ax.set_title('TODR with respect to temperature and headwind speed')
fig.colorbar(surf, shrink=0.5, aspect=5, pad=0.15)
plt.grid()
plt.savefig("Figure/3/3_TODR-Temp-V_HD.png", dpi=200)

# Plot 2D
fig, ax = plt.subplots()
pc = ax.contourf(X, Y, Z, levels=20, cmap="coolwarm")
cs = ax.contour(X, Y, Z, levels=10, colors="k", linewidths=0.5)
ax.clabel(cs, fmt="%.0f", fontsize=8)
ax.set_xlabel('Temperature [°C]')
ax.set_ylabel('Headwind speed [kn]')
ax.set_title('TODR with respect to temperature and headwind speed')
fig.colorbar(pc, label='TODR [m]')
plt.savefig("Figure/3/3_TODR-Temp-V_HD_2D.png", dpi=200)





