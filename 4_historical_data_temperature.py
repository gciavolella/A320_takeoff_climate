import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import os
from scipy import stats


# Open the data file registering M values as NaN and "valid" column as data
df = pd.read_csv("data_LFKJ.csv", na_values="M", parse_dates=["valid"])

######################
# Temperature data
######################

os.makedirs("Figure/4/4-2", exist_ok=True)

#-----------------------
# Means and missing data
#-----------------------

# Evaluate daily "D" mean temperatures in "tmpc" with respect to the column "valid"
T_daily = df.set_index("valid")["tmpc"].resample("D").mean()
T_month = T_daily.resample("ME").mean()
T_year = T_daily.resample("YE").mean()

#Evaluate missing data
missing = T_daily.isna() 
missing_month = missing.resample("ME").sum()

table = pd.DataFrame({"year": missing_month.index.year,
                      "month": missing_month.index.month,
                      "missing": missing_month.values})
table = table.pivot(index="year", columns="month", values="missing")

fig, ax = plt.subplots(figsize=(6, 10))
im = ax.imshow(table, cmap="Reds", aspect="auto")
ax.set_xticks(range(12))
ax.set_xticklabels(range(1, 13))
ax.set_yticks(range(len(table)))
ax.set_yticklabels(table.index, fontsize=6)
ax.set_xlabel("Month")
ax.set_ylabel("Year")
fig.colorbar(im, label="Days without data")
plt.savefig("Figure/4/4-2/4-2a_Missing_data_temperature.png", dpi=200)

#-----------------------
# Statistical analysis
#-----------------------

# A unique plot to use to have annual trend

def plot_annual(ax, series_year, ylabel, unit, exclude_1989=False):
    # Remove 1989 if requested
    if exclude_1989:
        series_year = series_year[series_year.index.year != 1989]
        
    series_year = series_year.dropna()
    x = series_year.index.year; y = series_year.values
    res = stats.linregress(x, y)

    ax.scatter(x, y, s=5)
    ax.plot(x, res.intercept + res.slope * x, "r")
    ax.text(0.05, 0.95,
            f"slope = {res.slope:.3g} {unit} per year\n"
            f"change {x.min()}-{x.max()} = {res.slope * (x.max() - x.min()):.2g} {unit}\n"
            f"p-value = {res.pvalue:.3g}",
            transform=ax.transAxes, va="top")
    ax.set_xlabel("Year")
    ax.set_ylabel(ylabel)

#### Annual trend

fig, ax = plt.subplots()
plot_annual(ax, T_year, "Mean temperature [°C]", "°C")
plt.savefig("Figure/4/4-2/4-2a_Mean_year_temperature.png", dpi=200)

# Create a unique subplot    
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
# without 1989 (missing data)
plot_annual(axes[0], T_year, "Mean temperature [°C]", "°C",
                  exclude_1989 = True)

#### Monthly trend

intercepts = []; slopes = []; pvalues = []
T_month_nomissing = T_month[missing_month <= 10]
for m in range(1, 13):
    T_m = T_month_nomissing[T_month_nomissing.index.month == m].dropna()
    res = stats.linregress(T_m.index.year, 
                           T_m.values)
    intercepts.append(res.intercept)  
    slopes.append(res.slope)     
    pvalues.append(res.pvalue)

axes[1].bar(range(1, 13), slopes)
axes[1].set_xticks(range(1, 13))
axes[1].set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
axes[1].set_xlabel("Month")
axes[1].set_ylabel("Trend [°C/year]")
for m in range(1, 13):
    if pvalues[m-1] <= 0.05:
        label = "*"
    else:
        label = "ns"
    axes[1].text(m, slopes[m-1], label, ha="center", va="bottom")

plt.tight_layout()
plt.savefig("Figure/4/4-2/4-2a_trend_temperature.png", dpi=200)


######################
# Two periods
######################

os.makedirs("Figure/4/4-3", exist_ok=True)

# We divide the year of study [1973,2025] into two periods: 
# [1973,1999] and [2000,2025] without considering 1989 and 
# months with more than 10 days of missing data as before

# A unique plot for the two period to use to have annual trend
def plot_two_periods(ax, series_year, ylabel, unit):
    
    # Split the yearly series into the two periods
    P1 = series_year[(series_year.index.year <= 1999) & (series_year.index.year != 1989)]
    P2 = series_year[series_year.index.year >= 2000]

    # Period 1 (green)
    x1 = P1.index.year; y1 = P1.values
    res1 = stats.linregress(x1, y1)
    ax.scatter(x1, y1, s=5, color="green")
    ax.plot(x1, res1.intercept + res1.slope * x1, color="green",
            label=f"1973-1999: {res1.slope:.3g} {unit} per year (p = {res1.pvalue:.3g})")

    # Period 2 (orange)
    x2 = P2.index.year; y2 = P2.values
    res2 = stats.linregress(x2, y2)
    ax.scatter(x2, y2, s=5, color="orange")
    ax.plot(x2, res2.intercept + res2.slope * x2, color="orange",
            label=f"2000-2025: {res2.slope:.3g} {unit} per year (p = {res2.pvalue:.3g})")

    ax.set_xlabel("Year")
    ax.set_ylabel(ylabel)
    ax.legend()

#Create a unique subplot
fig, axes = plt.subplots(2, 2, figsize=(11, 8))

#-----------------------
# Annual trend
#-----------------------

plot_two_periods(axes[0, 0], T_year.dropna(), "Mean year temperature [°C]", "°C")

#-----------------------
# Monthly trend
#-----------------------

# Evaluate daily "D" mean temperatures in "tmpc" with respect to the column "valid"
T_daily_P1 = T_daily[(T_daily.index.year <= 1999) & (T_daily.index.year != 1989)]
T_month_P1 = T_daily_P1.resample("ME").mean()

# Evaluate daily "D" mean temperatures in "tmpc" with respect to the column "valid"
T_daily_P2 = T_daily[T_daily.index.year >= 2000]
T_month_P2 = T_daily_P2.resample("ME").mean()

T_month_P1 = T_month_P1[missing_month <= 10]
T_month_P2 = T_month_P2[missing_month <= 10]

slopes_P1 = []; pvalues_P1 = []
slopes_P2 = []; pvalues_P2 = []

for m in range(1, 13):
    T_m_P1 = T_month_P1[T_month_P1.index.month == m].dropna()
    res_m = stats.linregress(T_m_P1.index.year, T_m_P1.values)
    slopes_P1.append(res_m.slope)
    pvalues_P1.append(res_m.pvalue)

    T_m_P2 = T_month_P2[T_month_P2.index.month == m].dropna()
    res_m = stats.linregress(T_m_P2.index.year, T_m_P2.values)
    slopes_P2.append(res_m.slope)
    pvalues_P2.append(res_m.pvalue)

months = np.arange(1, 13)
w = 0.3 # used to have nearby bars

axes[0,1].bar(months - w/2, slopes_P1, width=w, color="green", label="1973-1999", alpha=0.5)
axes[0,1].bar(months + w/2, slopes_P2, width=w, color="orange", label="2000-2025", alpha=0.5)

for m in range(1, 13):
    label1 = "*" if pvalues_P1[m-1] <= 0.05 else "ns"
    label2 = "*" if pvalues_P2[m-1] <= 0.05 else "ns"
    axes[0,1].text(m - w/2, slopes_P1[m-1], label1, ha="center", va="bottom", fontsize=7)
    axes[0,1].text(m + w/2, slopes_P2[m-1], label2, ha="center", va="bottom", fontsize=7)

axes[0, 1].set_xticks(months)
axes[0, 1].set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
axes[0, 1].set_xlabel("Month")
axes[0, 1].set_ylabel("Trend [°C/year]")
axes[0,1].legend()


#--------------------------------
# Winter trend (January-February)
#--------------------------------
T_winter = T_month_nomissing[T_month_nomissing.index.month.isin([1, 2])]
T_winter_year = T_winter.resample("YE").mean().dropna()
plot_two_periods(axes[1, 0], T_winter_year, "Mean winter temperature [°C]", "°C")


#---------------------------
# Summer trend (July-August)
#---------------------------

T_summer = T_month_nomissing[T_month_nomissing.index.month.isin([7, 8])]
T_summer_year = T_summer.resample("YE").mean().dropna()
plot_two_periods(axes[1, 1], T_summer_year, "Mean summer temperature [°C]", "°C")

#save subplot
plt.tight_layout()
plt.savefig("Figure/4/4-3/4-3_periods_temperature.png", dpi=200)

######################
# Distribution
######################

T_P1 = T_daily[(T_daily.index.year <= 1999) & (T_daily.index.year != 1989)].dropna()
T_P2 = T_daily[T_daily.index.year >= 2000].dropna()

fig, ax = plt.subplots()
ax.hist(T_P1, bins=50, density=True, alpha=0.5, color="green", label="1973-1999")
ax.hist(T_P2, bins=50, density=True, alpha=0.5, color="orange", label="2000-2025")
ax.axvline(T_P1.mean(), color="green", linestyle="--", label=f"mean 1973-1999: {T_P1.mean():.2f} °C")
ax.axvline(T_P2.mean(), color="orange", linestyle="--", label=f"mean 2000-2025: {T_P2.mean():.2f} °C")
ax.set_xlabel("Daily mean temperature [°C]")
ax.set_ylabel("Density")
ax.legend(fontsize=8)
plt.savefig("Figure/4/4-3/4-3_distribution_temperature.png", dpi=200)

