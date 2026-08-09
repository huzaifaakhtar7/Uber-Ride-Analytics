"""
Uber Ride Analytics - Full Analysis
Pure Python stack: Pandas • NumPy • Seaborn • Matplotlib
No database required — works directly on CSV data.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")

plt.style.use("seaborn-v0_8-whitegrid")
sns.set_palette("muted")

DATA_DIR = Path(__file__).parent / "data"
OUTPUT = Path(__file__).parent / "outputs"
OUTPUT.mkdir(exist_ok=True)


def save(name: str):
    plt.tight_layout()
    plt.savefig(OUTPUT / f"{name}.png", dpi=140, bbox_inches="tight")
    plt.close()
    print(f"  📊 {name}.png")


def section(t: str):
    print("\n" + "=" * 65)
    print(f"  {t}")
    print("=" * 65)


def load_data():
    print("📂 Loading data from CSV files...")
    customers = pd.read_csv(DATA_DIR / "customers.csv")
    drivers = pd.read_csv(DATA_DIR / "drivers.csv")
    vehicles = pd.read_csv(DATA_DIR / "vehicles.csv")
    rides = pd.read_csv(
        DATA_DIR / "rides.csv",
        parse_dates=["request_time", "pickup_time", "dropoff_time"],
    )
    print(f"   Customers : {len(customers):,}")
    print(f"   Drivers   : {len(drivers):,}")
    print(f"   Vehicles  : {len(vehicles):,}")
    print(f"   Rides     : {len(rides):,}")
    return customers, drivers, vehicles, rides


def main():
    print("🚀 Uber Ride Analytics Starting (CSV-based)...")

    customers, drivers, vehicles, rides = load_data()
    completed = rides[rides["status"] == "Completed"].copy()
    rides = rides.copy()
    rides["hour"] = rides["request_time"].dt.hour

    # ── 1. KPIs ──────────────────────────────────────────────────────────
    section("1. KPIs")
    kpis = pd.DataFrame({
        "total_rides": [len(rides)],
        "completed": [(rides["status"] == "Completed").sum()],
        "completion_rate": [round((rides["status"] == "Completed").mean() * 100, 2)],
        "total_revenue": [round(completed["fare_amount"].sum(), 2)],
        "avg_fare": [round(completed["fare_amount"].mean(), 2)],
        "avg_distance": [round(completed["distance_km"].mean(), 2)],
        "avg_duration": [round(completed["duration_mins"].mean(), 1)],
        "avg_cust_rating": [round(completed["customer_rating"].mean(), 2)],
    })
    print(kpis.T)
    kpis.to_csv(OUTPUT / "kpis.csv", index=False)

    # ── 2. Peak Hours ────────────────────────────────────────────────────
    section("2. Peak Hours Analysis")

    hourly_req = rides.groupby("hour").size().reset_index(name="requests")
    hourly_comp = (
        completed.groupby(completed["request_time"].dt.hour)
        .agg(completed=("ride_id", "count"), avg_fare=("fare_amount", "mean"))
        .reset_index()
        .rename(columns={"request_time": "hour"})
    )
    hourly_surge = rides.groupby("hour")["surge_multiplier"].mean().reset_index(name="avg_surge")

    hourly = (
        hourly_req
        .merge(hourly_comp, on="hour", how="left")
        .merge(hourly_surge, on="hour", how="left")
        .fillna(0)
    )
    hourly["avg_fare"] = hourly["avg_fare"].round(2)
    hourly["avg_surge"] = hourly["avg_surge"].round(2)
    hourly["completed"] = hourly["completed"].astype(int)
    print(hourly.to_string(index=False))

    fig, ax1 = plt.subplots(figsize=(12, 5))
    ax1.bar(hourly["hour"], hourly["requests"], color="#3498DB", alpha=0.7, label="Requests")
    ax1.set_xlabel("Hour of Day")
    ax1.set_ylabel("Ride Requests")
    ax2 = ax1.twinx()
    ax2.plot(hourly["hour"], hourly["avg_surge"], color="#E74C3C", marker="o", label="Avg Surge")
    ax2.set_ylabel("Avg Surge Multiplier")
    ax1.set_title("Peak Hours: Requests vs Surge Pricing", fontweight="bold")
    ax1.set_xticks(range(24))
    save("01_peak_hours")

    # ── 3. City-wise Performance ─────────────────────────────────────────
    section("3. City-wise Performance")

    city_base = rides.groupby("pickup_city").agg(
        rides=("ride_id", "count"),
        cancel_pct=("status", lambda s: (s == "Cancelled").mean() * 100),
    ).reset_index().rename(columns={"pickup_city": "city"})

    city_rev = (
        completed.groupby("pickup_city")
        .agg(revenue=("fare_amount", "sum"), avg_dist=("distance_km", "mean"))
        .reset_index()
        .rename(columns={"pickup_city": "city"})
    )

    cities = (
        city_base.merge(city_rev, on="city", how="left")
        .fillna(0)
        .sort_values("revenue", ascending=False)
    )
    cities["revenue"] = cities["revenue"].round(2)
    cities["avg_dist"] = cities["avg_dist"].round(2)
    cities["cancel_pct"] = cities["cancel_pct"].round(2)
    print(cities.to_string(index=False))

    plt.figure(figsize=(11, 6))
    sns.barplot(data=cities, x="revenue", y="city", palette="viridis")
    plt.title("Revenue by City", fontweight="bold")
    plt.xlabel("Revenue (₹)")
    save("02_city_revenue")

    # ── 4. Vehicle Type Analysis ─────────────────────────────────────────
    section("4. Vehicle Type Analysis")

    rides_v = rides.merge(vehicles[["vehicle_id", "vehicle_type"]], on="vehicle_id", how="left")
    completed_v = completed.merge(vehicles[["vehicle_id", "vehicle_type"]], on="vehicle_id", how="left")

    vtype_base = rides_v.groupby("vehicle_type").size().reset_index(name="rides")
    vtype_rev = (
        completed_v.groupby("vehicle_type")
        .agg(
            revenue=("fare_amount", "sum"),
            avg_fare=("fare_amount", "mean"),
            avg_dist=("distance_km", "mean"),
        )
        .reset_index()
    )
    vtype = (
        vtype_base.merge(vtype_rev, on="vehicle_type", how="left")
        .fillna(0)
        .sort_values("revenue", ascending=False)
    )
    vtype["revenue"] = vtype["revenue"].round(2)
    vtype["avg_fare"] = vtype["avg_fare"].round(2)
    vtype["avg_dist"] = vtype["avg_dist"].round(2)
    print(vtype.to_string(index=False))

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    sns.barplot(data=vtype, x="vehicle_type", y="rides", ax=axes[0], palette="coolwarm")
    axes[0].set_title("Rides by Vehicle Type")
    sns.barplot(data=vtype, x="vehicle_type", y="avg_fare", ax=axes[1], palette="coolwarm")
    axes[1].set_title("Avg Fare by Vehicle Type")
    save("03_vehicle_types")

    # ── 5. Driver Performance (Top 15) ───────────────────────────────────
    section("5. Driver Performance (Top 15)")

    total_per_drv = rides.groupby("driver_id").size().reset_index(name="total_rides")
    completed_drv = completed.merge(
        drivers[["driver_id", "first_name", "last_name", "city", "rating"]],
        on="driver_id",
    )
    top_drv = (
        completed_drv.groupby(["driver_id", "first_name", "last_name", "city", "rating"])
        .agg(
            completed=("ride_id", "count"),
            earnings=("fare_amount", "sum"),
            avg_cust_rating=("customer_rating", "mean"),
        )
        .reset_index()
        .merge(total_per_drv, on="driver_id")
        .sort_values("earnings", ascending=False)
        .head(15)
    )
    top_drv["driver_name"] = top_drv["first_name"] + " " + top_drv["last_name"]
    top_drv["earnings"] = top_drv["earnings"].round(2)
    top_drv["avg_cust_rating"] = top_drv["avg_cust_rating"].round(2)
    top_drv = top_drv.rename(columns={"rating": "driver_rating"})
    cols = [
        "driver_id", "driver_name", "city", "driver_rating",
        "total_rides", "completed", "earnings", "avg_cust_rating",
    ]
    print(top_drv[cols].to_string(index=False))
    top_drv[cols].to_csv(OUTPUT / "top_drivers.csv", index=False)

    # ── 6. Cancellation Analysis ─────────────────────────────────────────
    section("6. Cancellation Analysis")

    cancel = (
        rides.groupby("hour")
        .agg(
            total=("ride_id", "count"),
            cancelled=("status", lambda s: (s == "Cancelled").sum()),
        )
        .reset_index()
    )
    cancel["cancel_rate"] = (cancel["cancelled"] * 100 / cancel["total"]).round(2)
    print(cancel.to_string(index=False))

    plt.figure(figsize=(11, 5))
    sns.lineplot(data=cancel, x="hour", y="cancel_rate", marker="o", color="#E74C3C", linewidth=2)
    plt.fill_between(cancel["hour"], cancel["cancel_rate"], alpha=0.3, color="#E74C3C")
    plt.title("Cancellation Rate by Hour", fontweight="bold")
    plt.xlabel("Hour")
    plt.ylabel("Cancel Rate %")
    plt.xticks(range(24))
    save("04_cancellation_by_hour")

    # ── 7. Payment Methods ───────────────────────────────────────────────
    section("7. Payment Methods")

    pay_cnt = rides.groupby("payment_method").size().reset_index(name="cnt")
    pay_rev = (
        completed.groupby("payment_method")["fare_amount"]
        .sum()
        .reset_index(name="revenue")
    )
    pay = (
        pay_cnt.merge(pay_rev, on="payment_method", how="left")
        .fillna(0)
        .sort_values("cnt", ascending=False)
    )
    pay["revenue"] = pay["revenue"].round(2)
    print(pay.to_string(index=False))

    plt.figure(figsize=(8, 5))
    plt.pie(
        pay["cnt"],
        labels=pay["payment_method"],
        autopct="%1.1f%%",
        startangle=90,
        colors=sns.color_palette("Set2"),
    )
    plt.title("Payment Method Distribution", fontweight="bold")
    save("05_payment_methods")

    # ── 8. Distance vs Fare ──────────────────────────────────────────────
    section("8. Distance vs Fare Relationship")

    sample = (
        completed.merge(vehicles[["vehicle_id", "vehicle_type"]], on="vehicle_id")
        [["distance_km", "fare_amount", "surge_multiplier", "vehicle_type"]]
        .dropna(subset=["distance_km"])
    )
    n_sample = min(3000, len(sample))
    sample = sample.sample(n=n_sample, random_state=42)

    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        data=sample,
        x="distance_km",
        y="fare_amount",
        hue="vehicle_type",
        size="surge_multiplier",
        sizes=(20, 150),
        alpha=0.6,
    )
    plt.title("Distance vs Fare (sized by Surge)", fontweight="bold")
    plt.xlabel("Distance (km)")
    plt.ylabel("Fare (₹)")
    save("06_distance_vs_fare")

    # ── 9. Monthly Trend ─────────────────────────────────────────────────
    section("9. Monthly Trend")

    rides["month"] = rides["request_time"].dt.to_period("M").astype(str)
    completed = completed.copy()
    completed["month"] = completed["request_time"].dt.to_period("M").astype(str)

    monthly_rides = rides.groupby("month").size().reset_index(name="rides")
    monthly_rev = completed.groupby("month")["fare_amount"].sum().reset_index(name="revenue")
    monthly = (
        monthly_rides.merge(monthly_rev, on="month", how="left")
        .fillna(0)
        .sort_values("month")
    )
    monthly["revenue"] = monthly["revenue"].round(2)

    fig, ax1 = plt.subplots(figsize=(13, 5))
    ax1.bar(monthly["month"], monthly["rides"], color="#1ABC9C", alpha=0.7)
    ax1.set_ylabel("Rides")
    ax1.tick_params(axis="x", rotation=45)
    ax2 = ax1.twinx()
    ax2.plot(monthly["month"], monthly["revenue"], color="#8E44AD", marker="o", linewidth=2)
    ax2.set_ylabel("Revenue (₹)")
    ax1.set_title("Monthly Rides & Revenue", fontweight="bold")
    save("07_monthly_trend")

    section("ANALYSIS COMPLETE")
    print(f"✅ All charts & CSVs saved to {OUTPUT}/")


if __name__ == "__main__":
    main()
