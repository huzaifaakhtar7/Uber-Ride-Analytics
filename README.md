# 🚕 Uber Ride Analytics

**Premium end-to-end ride-hailing analytics project** built with pure Python — **no database required**.

Simulate a large-scale Indian ride-hailing platform (Uber / Ola style) with 25,000+ rides and generate deep operational insights with beautiful visualizations.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)
![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-150458?logo=pandas)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Ready%20to%20Run-brightgreen)

---

## ✨ Highlights

- **Zero database setup** — works entirely on CSV files
- Realistic synthetic data (Faker + NumPy) for Indian cities
- 7 professional charts + KPI & driver leaderboard reports
- Clean, production-ready code structure
- Ready to clone & run in < 2 minutes

---

## 📊 What This Project Analyzes

| Analysis | Description |
|----------|-------------|
| **KPIs** | Total rides, completion rate, revenue, avg fare, distance, duration, ratings |
| **Peak Hours** | Request volume vs surge pricing by hour of day |
| **Cities** | Revenue, ride volume & cancellation rate by city |
| **Vehicle Types** | Mini / Sedan / SUV / Auto / Bike performance |
| **Drivers** | Top 15 drivers by earnings + ratings |
| **Cancellations** | Cancellation rate by hour |
| **Payments** | UPI / Card / Cash / Wallet distribution |
| **Distance vs Fare** | Scatter with surge sizing & vehicle type |
| **Monthly Trend** | Rides & revenue over time |

---

## 🗂️ Project Structure

```
uber_ride_analytics/
├── data/                      # Synthetic CSV datasets
│   ├── customers.csv
│   ├── drivers.csv
│   ├── vehicles.csv
│   └── rides.csv
├── outputs/                   # Generated charts & reports
│   ├── 01_peak_hours.png
│   ├── 02_city_revenue.png
│   ├── ...
│   ├── kpis.csv
│   └── top_drivers.csv
├── generate_data.py           # Synthetic data generator
├── analysis.py                # Full analytics pipeline
├── requirements.txt
├── LICENSE
└── README.md
```

---

## ⚡ Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/uber_ride_analytics.git
cd uber_ride_analytics
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the analysis (data already included)

```bash
python analysis.py
```

That's it! Charts and reports will appear in the `outputs/` folder.

---

## 🔄 Optional: Regenerate Data

Want fresh synthetic data?

```bash
python generate_data.py
```

This creates ~3,000 customers, 800 drivers, 780+ vehicles and 25,000 rides with realistic Indian cities, locations, vehicle types and surge patterns.

Then re-run:

```bash
python analysis.py
```

---

## 🛠️ Tech Stack

- **Python 3.9+**
- **Pandas** — data manipulation & aggregation
- **NumPy** — numerical operations
- **Seaborn + Matplotlib** — publication-quality visualizations
- **Faker** — realistic synthetic data generation

No MySQL, no SQLAlchemy, no external services required.

---

## 📈 Sample Insights You Get

- Morning & evening peak hours with surge pricing
- Top revenue-generating cities across India
- Which vehicle types earn the most
- Driver leaderboard by earnings
- Cancellation patterns by time of day
- UPI dominance in payments
- Clear distance–fare relationship with surge effect
- Monthly growth trends

---

## 🎯 Skills Demonstrated

- End-to-end data pipeline (generate → analyze → visualize)
- Complex Pandas merges, groupbys & time-based analysis
- Business KPI design for ride-hailing
- Clean visualization storytelling
- Production-ready project structure for GitHub

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

Feel free to open issues or submit pull requests if you want to add more analyses, improve the data generator, or enhance the charts.

---

**Made for learning • Portfolio-ready • Zero friction setup**
