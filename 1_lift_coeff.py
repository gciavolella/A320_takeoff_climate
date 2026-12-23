import numpy as np
import matplotlib.pyplot as plt
from openap.thrust import Thrust
import os

os.makedirs("Figure/1", exist_ok=True)

######################
# Parameters
######################

S = 124 # m^2 - wing reference area
mu = 0.02 # rolling friction coefficient (from Gratton)
g = 9.81 # m/s^2 - gravital acceleration

airborne = 79 # Aircraft airborne acceleration phase from lift-off to 35ft above take-off surface

# Drag
rho = 1.225 # kg/m^3 - air density (T = 15°C, P = 101325 Pa)
Cd01 = 0.018 
gear = 0.017
Cd0 = Cd01 + gear
k = 0.039 # Lift-induced Coefficient

######################
# Function definition
######################

# Equation for acceleration a (from Gratton)
def acceleration(rho, V, S, Cd0, k, CL, T, mu, m, g) : 
    
    D = 1/2 * rho * V**2 * S * (Cd0 + k * CL**2) # Cd = Cd0 + k CL**2  Drag Coefficient
    L = 1/2 * rho * V**2 * S * CL
    W = m * g
    
    a= ( T - D + mu * L - W * mu )/ m
    
    return a

# Equation for TODR (from Gratton)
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

############################################
# Calibration of optimum lift coefficient CL
############################################

#-----------------------
# Parameters
#-----------------------

# Take-off mass (from Gratton)
m = np.array([61235, 63503, 65771, 68039, 70307, 72575, 74843, 77111])

# Manufacturer TODR (from Gratton)
manuf_TODR = np.array([1233, 1344, 1455, 1579, 1689, 1798, 1946, 2134])

# Lift coefficient (CL = 1 to CL = 2 in increments of 0.01, as in Williams)
CL = np.arange(1, 2.001, 0.01)

thr_a320 = Thrust(ac="A320", eng="V2500-A1")
Vto = np.array([74.5, 85.3, 96]) # minimum, optimum and maximum take-off 
                                 # speed m/s, (from Williams)
Vto_kt = Vto / 0.5144   # in knots

#-------------------------
# Procedure as in Williams
#-------------------------

imin = np.zeros(len(Vto_kt), dtype=int)
CLmin = np.zeros(len(Vto_kt))
RMSD = np.zeros((len(Vto_kt), len(CL)))
model_TODR_CLmin = np.zeros((len(Vto_kt), len(m)))

for j in range(len(Vto_kt)):
    T = thr_a320.takeoff(tas=Vto_kt[j], alt=0)

    for i in range(len(CL)):
        model_TODR = np.array([TODR(mass, g, rho, S, CL[i], T, airborne)
                               for mass in m])
        # Root–mean–squared difference (RMSD) for each mass
        RMSD[j,i] = np.sqrt(np.mean((model_TODR - manuf_TODR)**2))
    
    # CL that gives the lowest RMSD
    imin[j] =  np.argmin(RMSD[j])   
    CLmin[j] = CL[imin[j]]
    model_TODR_CLmin[j,:] = np.array([TODR(mass, g, rho, S, CLmin[j],
                                           T, airborne) for mass in m])
    print(f"V_take_off = {Vto[j]} m/s: optimal CL = {CLmin[j]:.2f}")

#----------------------------------------------------------
# Plot with CL =1.7 and V_take_off = V_take_off = 85.3 m/s
#----------------------------------------------------------

fig, axes = plt.subplots(1, 2, figsize=(10, 4))

# Calibration of CL
axes[0].plot(CL, RMSD[1])
axes[0].axvline(CLmin[1], linestyle="--", color="grey")   # marks the minimum
axes[0].set_xlabel("$C_L$")
axes[0].set_title(f"V_take_off = {Vto[1]} m/s")
axes[0].set_ylabel("RMSD [m]")
plt.tight_layout() 
axes[0].grid() 

# TODR v mass
axes[1].plot(m, model_TODR_CLmin[1,:],'b-s', label = "This model") 
axes[1].plot(m, manuf_TODR,'r--o', label = "Manufacturer")
axes[1].set_xlabel("Mass [kg]")
axes[1].set_title(f"V_take_off = {Vto[1]} m/s")
axes[1].set_ylabel("TODR [m]")
plt.tight_layout()
axes[1].legend() 
plt.grid()
plt.savefig("Figure/1/1_TODR-m.png", dpi=200)


     
    
    
    
    
    