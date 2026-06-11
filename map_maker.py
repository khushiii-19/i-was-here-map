import json
import os
import folium
from geopy.geocoders import Nominatim
import base64

DATA_FILE = "data.json"

# Load places 
def load_places():
    """Load saved places from the JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

# Save place 
def save_place(city, country, memory, photo=""):
    """Save a new place — geopy fetches coordinates automatically"""
    places = load_places()

    # geopy to get coordinates from city name
    geolocator = Nominatim(user_agent="i-was-here-map")
    location = geolocator.geocode(f"{city}, {country}")

    if location is None:
        print(f"Could not find: {city}, {country}")
        return False

    new_place = {
        "city": city,
        "country": country,
        "memory": memory,
        "photo": photo,
        "lat": location.latitude,
        "lon": location.longitude
    }

    places.append(new_place)

    with open(DATA_FILE, "w") as f:
        json.dump(places, f, indent=4)

    print(f"Saved: {city}, {country} ({location.latitude}, {location.longitude})")
    return True

# Delete a place
def delete_place(index):
    """Delete a place by its index in the list"""
    places = load_places()
    if 0 <= index < len(places):
        removed = places.pop(index)
        with open(DATA_FILE, "w") as f:
            json.dump(places, f, indent=4)
        print(f"Deleted: {removed['city']}")
        return True
    return False

# Edit a place
def edit_place(index, city=None, country=None, memory=None, photo=None):
    """Edit specific fields of a saved place"""
    places = load_places()
    if 0 <= index < len(places):
        if city:    places[index]["city"]    = city
        if country: places[index]["country"] = country
        if memory:  places[index]["memory"]  = memory
        if photo is not None:
            places[index]["photo"] = photo
        with open(DATA_FILE, "w") as f:
            json.dump(places, f, indent=4)
        print(f"Updated: {places[index]['city']}")
        return True
    return False

# Generate map 
def generate_map():
    """Generate an interactive HTML map with all saved places"""
    places = load_places()

    if not places:
        print("No places to map!")
        return

    # Center map on the first place
    center_lat = places[0]["lat"]
    center_lon = places[0]["lon"]

    # Create the map
    my_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=5,
        tiles="CartoDB positron"
    )

    # Add a marker for each place
    for place in places:
        # Build the popup content
        popup_html = f"""
        <div style="font-family: Helvetica, sans-serif; width: 200px;">
            <h3 style="margin: 0 0 5px; color: #2d5a3d;">
                {place['city']}, {place['country']}
            </h3>
            <p style="margin: 0; color: #555; font-size: 13px;">
                "{place['memory']}"
            </p>
        </div>
        """

        # If there's a photo, add it to the popup
        if place.get("photo"):
            photo_path = f"photos/{place['photo']}"
            if os.path.exists(photo_path):
                with open(photo_path, "rb") as img:
                    encoded = base64.b64encode(img.read()).decode()
                ext = place["photo"].split(".")[-1].lower()
                if ext == "jpg":
                    ext = "jpeg"
                popup_html = f"""
                <div style="font-family: Helvetica, sans-serif; width: 220px;">
                    <img src="data:image/{ext};base64,{encoded}" width="200"
                         style="border-radius: 8px; margin-bottom: 6px;">
                    <h3 style="margin: 0 0 5px; color: #2d5a3d;">
                        {place['city']}, {place['country']}
                    </h3>
                    <p style="margin: 0; color: #555; font-size: 13px;">
                        "{place['memory']}"
                    </p>
                </div>
                """

        # Create the marker with a custom green icon
        folium.Marker(
            location=[place["lat"], place["lon"]],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=f"📍 {place['city']}",
            icon=folium.Icon(color="green", icon="info-sign")
        ).add_to(my_map)

    # Save the map
    output_path = os.path.join("output", "my_map.html")
    my_map.save(output_path)
    print(f"Map saved to {output_path}")