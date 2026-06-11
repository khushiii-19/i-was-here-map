import json
import os

# Path to our data file
DATA_FILE = "data.json"

def load_places():
    """Load saved places from the JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []  # If file doesn't exist yet, return empty list

def save_place(city, country, memory, lat, lon):
    """Save a new place to the JSON file"""
    places = load_places()  # Load existing places first
    
    new_place = {
        "city": city,
        "country": country,
        "memory": memory,
        "lat": lat,
        "lon": lon
    }
    
    places.append(new_place)  # Add new place to the list
    
    with open(DATA_FILE, "w") as f:
        json.dump(places, f, indent=4)  # Save everything back
    
    print(f"Saved: {city}, {country}")
