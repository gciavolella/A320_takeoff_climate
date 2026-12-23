import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import os
from scipy import stats

# Open the data file registering M values as NaN and "valid" column as data
df = pd.read_csv("data_LFKJ.csv", na_values="M", parse_dates=["valid"])

os.makedirs("Figure/4/4-2", exist_ok=True)
######################
# Headwind data
######################

#-----------------------
# Headwind component
#-----------------------

# Headwind component on the runway
HW_runway = np.where(df["drct"].between(110,290),
              df["sknt"] * np.cos(np.deg2rad(df["drct"] - 200)),   
              df["sknt"] * np.cos(np.deg2rad(df["drct"] - 20)) )
df["HW_runway"] = HW_runway * 0.5144 # m/s

#-----------------------
# Means and missing data
#-----------------------

#Evaluate daily means 
HW_runway_daily = df.set_index("valid")["HW_runway"].resample("D").mean()
HW_runway_month = HW_runway_daily.resample("ME").mean()
HW_runway_year = HW_runway_daily.resample("YE").mean()

#Evaluate missing data
missing = HW_runway_daily.isna() 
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
plt.savefig("Figure/4/4-2/4-2b_Missing_data_headwind.png", dpi=200)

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
plot_annual(ax, HW_runway_year, "Mean year HW [m/s]", "m/s")
plt.savefig("Figure/4/4-2/4-2b_Mean_year_HW.png", dpi=200)

# Create a unique subplot    
fig, axes = plt.subplots(2, 2, figsize=(11, 8))
# without 1989 (missing data)
plot_annual(axes[0,0], HW_runway_year, "Mean year HW [m/s]", "m/s",
                  exclude_1989 = True)

#### Monthly trend

intercepts = []; slopes = []; pvalues = []
HW_runway_month_nomissing = HW_runway_month[missing_month <= 10]
for m in range(1, 13):
    HW_m = HW_runway_month_nomissing[
        HW_runway_month_nomissing.index.month == m].dropna()
    res = stats.linregress(HW_m.index.year, 
                           HW_m.values)
    intercepts.append(res.intercept)  
    slopes.append(res.slope)     
    pvalues.append(res.pvalue)

with open("Figure/4/4-2/4-2b_res_month_nomissing_HW.txt", "w") as file:
  file.write(f"{'Intercept':<20} {'Slope':<20} {'P-value':<20}\n")
  file.write("-" * 60 + "\n")
  for i, s, p in zip(intercepts, slopes, pvalues):
    file.write(f"{i:<20.6f} {s:<20.6f} {p:<20.6e}\n")

axes[0,1].bar(range(1, 13), slopes)
axes[0,1].set_xticks(range(1, 13))
axes[0,1].set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
axes[0,1].set_xlabel("Month")
axes[0,1].set_ylabel("Trend [m/s per year]")
for m in range(1, 13):
    if pvalues[m-1] <= 0.05:
        label = "*"
    else:
        label = "ns"
    axes[0,1].text(m, slopes[m-1], label, ha="center", va="bottom")


#### Winter Trend (January-February)

HW_winter = HW_runway_month_nomissing[
    HW_runway_month_nomissing.index.month.isin([1,2])]

HW_winter_year = HW_winter.resample("YE").mean().dropna()

plot_annual(axes[1,0], HW_winter_year, "Mean winter HW [m/s]", "m/s",
                  exclude_1989 = True)


#### Summer Trend (July-August)

HW_summer = HW_runway_month_nomissing[
    HW_runway_month_nomissing.index.month.isin([7,8])]

HW_summer_year = HW_summer.resample("YE").mean().dropna()

plot_annual(axes[1,1], HW_summer_year, "Mean summer HW [m/s]", "m/s",
                  exclude_1989 = True)

# save subplot
plt.tight_layout()
plt.savefig("Figure/4/4-2/4-2b_trend_HW.png", dpi=200)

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

plot_two_periods(axes[0, 0], HW_runway_year.dropna(), "Mean year HW [m/s]", 
                 "m/s")

#-----------------------
# Monthly trend
#-----------------------
 
# Evaluate daily "D" mean HW with respect to the column "valid"
HW_runway_daily_P1 = HW_runway_daily[(HW_runway_daily.index.year <= 1999) & (HW_runway_daily.index.year != 1989)]
HW_runway_month_P1 = HW_runway_daily_P1.resample("ME").mean()

# Evaluate daily "D" mean HW with respect to the column "valid"
HW_runway_daily_P2 = HW_runway_daily[HW_runway_daily.index.year >= 2000]
HW_runway_month_P2 = HW_runway_daily_P2.resample("ME").mean()


HW_runway_month_P1 = HW_runway_month_P1[missing_month <= 10]
HW_runway_month_P2 = HW_runway_month_P2[missing_month <= 10]

slopes_P1 = []; pvalues_P1 = []
slopes_P2 = []; pvalues_P2 = []

for m in range(1, 13):
    HW_runway_m_P1 = HW_runway_month_P1[HW_runway_month_P1.index.month == m].dropna()
    res_m = stats.linregress(HW_runway_m_P1.index.year, HW_runway_m_P1.values)
    slopes_P1.append(res_m.slope)
    pvalues_P1.append(res_m.pvalue)

    HW_runway_m_P2 = HW_runway_month_P2[HW_runway_month_P2.index.month == m].dropna()
    res_m = stats.linregress(HW_runway_m_P2.index.year, HW_runway_m_P2.values)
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

axes[0,1].set_xticks(months)
axes[0,1].set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
axes[0,1].set_xlabel("Month")
axes[0,1].set_ylabel("Trend [m/s per year]")
axes[0,1].legend()
 

#--------------------------------
# Winter trend (January-February)
#--------------------------------
HW_winter = HW_runway_month_nomissing[HW_runway_month_nomissing.index.month.isin([1, 2])]
HW_winter_year = HW_winter.resample("YE").mean().dropna()
plot_two_periods(axes[1,0], HW_winter_year, "Mean winter HW [m/s]", "m/s")

   
#---------------------------
# Summer trend (July-August)
#---------------------------

HW_summer = HW_runway_month_nomissing[HW_runway_month_nomissing.index.month.isin([7, 8])]
HW_summer_year = HW_summer.resample("YE").mean().dropna()
plot_two_periods(axes[1,1], HW_summer_year, "Mean summer HW [m/s]", "m/s")

# save subplot
plt.tight_layout()
plt.savefig("Figure/4/4-3/4-3_period_HW.png", dpi=200)

######################
# Distribution
######################

HW_runway_P1 = HW_runway_daily[(HW_runway_daily.index.year <= 1999) & (HW_runway_daily.index.year != 1989)].dropna()
HW_runway_P2 = HW_runway_daily[HW_runway_daily.index.year >= 2000].dropna()

fig, ax = plt.subplots()
ax.hist(HW_runway_P1, bins=50, density=True, alpha=0.5, color="green", label="1973-1999")
ax.hist(HW_runway_P2, bins=50, density=True, alpha=0.5, color="orange", label="2000-2025")
ax.axvline(HW_runway_P1.mean(), color="green", linestyle="--", 
           label=f"mean 1973-1999: {HW_runway_P1.mean():.2f} m/s")
ax.axvline(HW_runway_P2.mean(), color="orange", linestyle="--", 
           label=f"mean 2000-2025: {HW_runway_P2.mean():.2f} m/s")
ax.set_xlabel("Daily mean HW [m/s]")
ax.set_ylabel("Density")
ax.legend(fontsize=8)
plt.savefig("Figure/4/4-3/4-3_distribution_HW.png", dpi=200)






