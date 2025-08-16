# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import time
import random
import math
import requests

app = FastAPI()

# Add CORS middleware to allow your React Native app to connect.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variable to store the latest location data
# Initial location set to Thiruvananthapuram, Kerala per the context.
current_user_location = {'latitude': 8.5241, 'longitude': 76.9366}

# Pydantic models for data validation and structure
class ChargingStation(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    status: str  # "available", "occupied", "almost finished"
    available_chargers: int
    total_chargers: int
    distance: float = 0.0
    travel_time_min: float = 0.0

class LocationInput(BaseModel):
    latitude: float
    longitude: float

class RoutePlannerInput(BaseModel):
    car_range: int      # Car's maximum range in KM
    destination: dict
    
class RoutePlannerOutput(BaseModel):
    recommendation: str
    current_charge: int
    travel_time_to_dest: float = 0.0
    destination_location: dict
    station_suggestion: Optional[ChargingStation] = None

# Your OpenChargeMap API key. Get this from your OpenChargeMap account.
OPENCHARGE_API_KEY = "ENTER_API_KEY_HERE"

# We'll use a cache to avoid hitting the API on every request
STATION_CACHE = []
last_api_fetch = time.time()

# Function to fetch data from OpenChargeMap
def fetch_stations_from_api():
    global STATION_CACHE, last_api_fetch
    if time.time() - last_api_fetch < 300 and STATION_CACHE:
        return STATION_CACHE

    print("Fetching real data from OpenChargeMap API...")
    
    params = {
        "key": OPENCHARGE_API_KEY,
        "countrycode": "IN",
        "maxresults": 50,
        "compact": True,
        "verbose": False,
        "latitude": 10.5, # Center of Kerala
        "longitude": 76.5,
        "distance": 200, # Search radius in KM
        "distanceunit": "KM"
    }
    
    try:
        response = requests.get("https://api.openchargemap.io/v3/poi/", params=params)
        response.raise_for_status()
        data = response.json()
        
        real_stations = []
        for item in data:
            if item.get("AddressInfo", {}).get("Latitude") and item.get("AddressInfo", {}).get("Longitude"):
                real_stations.append(ChargingStation(
                    id=item.get("ID"),
                    name=item.get("AddressInfo", {}).get("Title", "Unknown Station"),
                    latitude=item.get("AddressInfo").get("Latitude"),
                    longitude=item.get("AddressInfo").get("Longitude"),
                    status=random.choice(["available", "occupied", "almost finished"]),
                    available_chargers=random.randint(0, 3),
                    total_chargers=random.randint(3, 4),
                ))
        STATION_CACHE = real_stations
        last_api_fetch = time.time()
        return real_stations

    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from OpenChargeMap: {e}")
        return []

# Helper function to calculate distance using Haversine formula
def calculate_distance(loc1, loc2):
    R = 6371  # Radius of Earth in kilometers
    lat1_rad = math.radians(loc1.get("latitude", 0))
    lon1_rad = math.radians(loc1.get("longitude", 0))
    
    if isinstance(loc2, dict):
        lat2_rad = math.radians(loc2.get("latitude", 0))
        lon2_rad = math.radians(loc2.get("longitude", 0))
    else:
        lat2_rad = math.radians(loc2.latitude)
        lon2_rad = math.radians(loc2.longitude)

    d_lat = lat2_rad - lat1_rad
    d_lon = lon2_rad - lon1_rad

    a = math.sin(d_lat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(d_lon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c

# Helper function to simulate dynamic traffic
def get_traffic_multiplier():
    return random.uniform(1.0, 1.5)

# --- API Endpoints ---
@app.post("/update-location")
async def update_user_location(location: LocationInput):
    global current_user_location
    current_user_location = {'latitude': location.latitude, 'longitude': location.longitude}
    return {"message": "Location updated successfully."}

@app.get("/current-location")
async def get_user_location():
    return current_user_location

@app.get("/stations", response_model=List[ChargingStation])
async def get_charging_stations():
    return fetch_stations_from_api()

@app.post("/plan-route", response_model=RoutePlannerOutput)
async def plan_route(input_data: RoutePlannerInput):
    current_charge = random.randint(10, 90)
    current_car_range = current_charge * (input_data.car_range / 100)
    
    traffic_multiplier = get_traffic_multiplier()
    dist_to_destination = calculate_distance(current_user_location, input_data.destination)
    travel_time_to_dest = (dist_to_destination / 60) * 60 * traffic_multiplier
    
    if current_car_range >= dist_to_destination:
        return RoutePlannerOutput(
            recommendation=f"Current charge is {current_charge}%. You have enough charge to reach your destination! The destination is {dist_to_destination:.2f} KM away.",
            current_charge=current_charge,
            travel_time_to_dest=travel_time_to_dest,
            destination_location=input_data.destination
        )

    real_stations = fetch_stations_from_api()
    reachable_stations = []
    for station in real_stations:
        dist_to_station = calculate_distance(current_user_location, station)
        if dist_to_station <= current_car_range:
            reachable_stations.append({**station.dict(), "distance": dist_to_station})
    
    if not reachable_stations:
        return RoutePlannerOutput(
            recommendation=f"Current charge is {current_charge}%. Warning: Your car cannot reach any charging stations. Please pull over immediately.",
            current_charge=current_charge,
            destination_location=input_data.destination
        )
    
    available_stations = [s for s in reachable_stations if s["status"] != "occupied"]
    
    if available_stations:
        closest_station = sorted(available_stations, key=lambda s: s["distance"])[0]
    else:
        closest_station = sorted(reachable_stations, key=lambda s: s["distance"])[0]

    closest_station.pop('travel_time_min', None)
    travel_time_to_station = (closest_station['distance'] / 60) * 60 * traffic_multiplier
    dist_from_station_to_dest = calculate_distance(closest_station, input_data.destination)
    
    recommendation = ""
    if closest_station['status'] == 'occupied':
        recommendation += "All reachable stations are currently occupied. "

    if input_data.car_range >= dist_from_station_to_dest:
        recommendation += f"You need to charge. The best option is '{closest_station['name']}' ({closest_station['distance']:.2f} KM away, approx. {travel_time_to_station:.0f} min). A full charge there will get you to your destination."
    else:
        recommendation += f"You need to charge at '{closest_station['name']}' ({closest_station['distance']:.2f} KM away). However, a full charge may not be enough to reach your final destination. Plan for another stop."
            
    return RoutePlannerOutput(
        recommendation=recommendation,
        current_charge=current_charge,
        travel_time_to_dest=travel_time_to_station,
        destination_location=input_data.destination,
        station_suggestion=ChargingStation(**closest_station, travel_time_min=travel_time_to_station)
    )