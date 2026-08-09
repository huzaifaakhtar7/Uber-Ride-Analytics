"""
Uber Ride Analytics - Synthetic Data Generator
Generates realistic Indian ride-hailing data (customers, drivers, vehicles, rides)
and saves everything as CSV files in the data/ folder.
"""
import random
from datetime import datetime, timedelta
from faker import Faker
import pandas as pd
import numpy as np
from pathlib import Path

fake = Faker('en_IN')
Faker.seed(42)
np.random.seed(42)
random.seed(42)

OUTPUT_DIR = Path(__file__).parent / "data"
OUTPUT_DIR.mkdir(exist_ok=True)

N_CUSTOMERS = 3000
N_DRIVERS = 800
N_RIDES = 25000
START = datetime(2024, 1, 1)
END = datetime(2025, 12, 31)

CITIES = ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Lucknow"]
VEHICLE_TYPES = ["Mini", "Sedan", "SUV", "Auto", "Bike"]
VEHICLE_WEIGHTS = [0.35, 0.25, 0.12, 0.18, 0.10]
BRANDS = {
    "Mini": ["Maruti", "Hyundai", "Tata"],
    "Sedan": ["Honda", "Hyundai", "Maruti", "Toyota"],
    "SUV": ["Mahindra", "Tata", "Hyundai", "Kia"],
    "Auto": ["Bajaj", "Piaggio"],
    "Bike": ["Honda", "TVS", "Bajaj", "Hero"]
}

LOCATIONS = {
    "Mumbai": ["Andheri", "Bandra", "Colaba", "Powai", "Dadar", "Worli", "Thane", "Navi Mumbai"],
    "Delhi": ["Connaught Place", "Saket", "Rohini", "Dwarka", "Karol Bagh", "Nehru Place", "Gurgaon"],
    "Bengaluru": ["Koramangala", "Indiranagar", "Whitefield", "MG Road", "HSR Layout", "Electronic City"],
    "Hyderabad": ["Hitech City", "Banjara Hills", "Gachibowli", "Secunderabad", "Madhapur"],
    "Chennai": ["T Nagar", "Anna Nagar", "Adyar", "Velachery", "OMR"],
    "Pune": ["Hinjewadi", "Koregaon Park", "Baner", "Viman Nagar", "Kothrud"],
    "Kolkata": ["Park Street", "Salt Lake", "Howrah", "New Town"],
    "Ahmedabad": ["SG Highway", "Navrangpura", "Satellite", "CG Road"],
    "Jaipur": ["MI Road", "Vaishali Nagar", "Malviya Nagar", "C-Scheme"],
    "Lucknow": ["Hazratganj", "Gomti Nagar", "Aliganj", "Indira Nagar"]
}

def gen_customers(n=N_CUSTOMERS):
    print(f"Generating {n} customers...")
    data = []
    for i in range(1, n+1):
        data.append({
            "customer_id": i,
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": f"rider{i}@example.com",
            "phone": fake.phone_number(),
            "city": random.choice(CITIES),
            "registration_date": fake.date_between(start_date=START - timedelta(days=400), end_date=END - timedelta(days=30)),
            "rating": round(random.uniform(3.5, 5.0), 2)
        })
    df = pd.DataFrame(data)
    df.to_csv(OUTPUT_DIR / "customers.csv", index=False)
    print(f"  → {len(df)} customers")
    return df

def gen_drivers(n=N_DRIVERS):
    print(f"Generating {n} drivers...")
    data = []
    for i in range(1, n+1):
        data.append({
            "driver_id": i,
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "phone": fake.phone_number(),
            "city": random.choice(CITIES),
            "license_number": f"DL{random.randint(100000,999999)}{i}",
            "rating": round(random.uniform(3.8, 4.98), 2),
            "total_rides": 0,
            "joined_date": fake.date_between(start_date=datetime(2021,1,1), end_date=START),
            "status": np.random.choice(["Active", "Inactive", "Suspended"], p=[0.88, 0.09, 0.03])
        })
    df = pd.DataFrame(data)
    df.to_csv(OUTPUT_DIR / "drivers.csv", index=False)
    print(f"  → {len(df)} drivers")
    return df

def gen_vehicles(drivers_df):
    print("Generating vehicles...")
    data = []
    vid = 1
    for _, d in drivers_df.iterrows():
        if d["status"] == "Suspended":
            continue
        vtype = np.random.choice(VEHICLE_TYPES, p=VEHICLE_WEIGHTS)
        brand = random.choice(BRANDS[vtype])
        data.append({
            "vehicle_id": vid,
            "driver_id": int(d["driver_id"]),
            "vehicle_type": vtype,
            "brand": brand,
            "model": fake.word().title() + str(random.randint(10,99)),
            "year": random.randint(2016, 2024),
            "plate_number": f"{random.choice(['MH','DL','KA','TS','TN','GJ'])}{random.randint(10,99)}{fake.lexify('??').upper()}{random.randint(1000,9999)}"
        })
        vid += 1
    df = pd.DataFrame(data)
    df.to_csv(OUTPUT_DIR / "vehicles.csv", index=False)
    print(f"  → {len(df)} vehicles")
    return df

def gen_rides(n=N_RIDES, customers_df=None, drivers_df=None, vehicles_df=None):
    print(f"Generating {n} rides...")
    active_drivers = drivers_df[drivers_df["status"]=="Active"]["driver_id"].tolist()
    driver_vehicle = dict(zip(vehicles_df["driver_id"], vehicles_df["vehicle_id"]))
    driver_city = dict(zip(drivers_df["driver_id"], drivers_df["city"]))
    
    rides = []
    for i in range(1, n+1):
        cust = customers_df.sample(1).iloc[0]
        # Prefer same city drivers
        same_city_drivers = [d for d in active_drivers if driver_city.get(d) == cust["city"]]
        if same_city_drivers and random.random() < 0.75:
            did = random.choice(same_city_drivers)
        else:
            did = random.choice(active_drivers)
        
        city = driver_city.get(did, random.choice(CITIES))
        locs = LOCATIONS.get(city, ["Central", "North", "South", "East", "West"])
        pickup = random.choice(locs)
        drop = random.choice([l for l in locs if l != pickup] or locs)
        
        # Time distribution - peak hours bias
        probs = np.array([
            0.01,0.01,0.01,0.01,0.02,0.03,0.05,0.07,0.08,0.06,
            0.05,0.05,0.05,0.05,0.05,0.05,0.06,0.08,0.09,0.07,
            0.05,0.03,0.02,0.01
        ])
        probs = probs / probs.sum()
        hour = int(np.random.choice(range(24), p=probs))
        day_offset = int(np.random.beta(1.5, 1.2) * (END - START).days)
        req_time = START + timedelta(days=day_offset, hours=hour, minutes=random.randint(0,59))
        
        status = np.random.choice(["Completed", "Cancelled", "No-Show"], p=[0.82, 0.14, 0.04])
        distance = round(random.uniform(1.5, 35), 2)
        duration = int(distance * random.uniform(2.5, 4.5) + random.randint(0,15))
        
        base_fare = 30 + distance * random.uniform(12, 22)
        # Surge in peak
        surge = 1.0
        if hour in [8,9,18,19,20] and random.random() < 0.4:
            surge = round(random.uniform(1.2, 2.5), 2)
        fare = round(base_fare * surge, 2)
        
        pickup_time = req_time + timedelta(minutes=random.randint(3, 12)) if status != "Cancelled" else None
        dropoff_time = pickup_time + timedelta(minutes=duration) if status == "Completed" and pickup_time else None
        
        rides.append({
            "ride_id": i,
            "customer_id": int(cust["customer_id"]),
            "driver_id": did,
            "vehicle_id": driver_vehicle.get(did),
            "pickup_location": pickup,
            "dropoff_location": drop,
            "pickup_city": city,
            "request_time": req_time.strftime("%Y-%m-%d %H:%M:%S"),
            "pickup_time": pickup_time.strftime("%Y-%m-%d %H:%M:%S") if pickup_time else None,
            "dropoff_time": dropoff_time.strftime("%Y-%m-%d %H:%M:%S") if dropoff_time else None,
            "distance_km": distance if status == "Completed" else None,
            "duration_mins": duration if status == "Completed" else None,
            "fare_amount": fare if status == "Completed" else round(fare * 0.3, 2),  # cancellation fee sometimes
            "surge_multiplier": surge,
            "payment_method": np.random.choice(["Cash", "UPI", "Card", "Wallet"], p=[0.15, 0.55, 0.18, 0.12]),
            "status": status,
            "customer_rating": round(random.uniform(3.0, 5.0), 1) if status == "Completed" else None,
            "driver_rating": round(random.uniform(3.5, 5.0), 1) if status == "Completed" else None,
        })
    
    df = pd.DataFrame(rides)
    df.to_csv(OUTPUT_DIR / "rides.csv", index=False)
    print(f"  → {len(df)} rides")
    return df

def main():
    print("="*60)
    print("Uber Ride Analytics - Data Generation")
    print("="*60)
    cust = gen_customers()
    driv = gen_drivers()
    veh = gen_vehicles(driv)
    gen_rides(customers_df=cust, drivers_df=driv, vehicles_df=veh)
    print("\n✅ Done! Data in ./data/")

if __name__ == "__main__":
    main()
