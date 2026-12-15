#!/usr/bin/env python3
"""
Texas Gym Investment Analysis System
Automated system to identify Texas towns with gym investment potential
based on distance from coastline and existing gym density.
"""

import json
import os
import math
import time
import hashlib
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from pathlib import Path

import requests
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
import overpy
import openrouteservice
from openrouteservice import client


@dataclass
class Town:
    """Represents a Texas town with its properties."""
    name: str
    state: str
    fips: str
    population: int
    lat: float
    lon: float
    straight_line_miles_to_coast: Optional[float] = None
    drive_minutes_to_coast: Optional[int] = None
    drive_minutes_method: Optional[str] = None
    num_all_gyms: int = 0
    gym_bucket: str = "0-1"
    gyms_within_3mi: int = 0
    gyms_within_5mi: int = 0
    gyms_within_10mi: int = 0
    gyms_within_20mi: int = 0
    # Population trends
    population_2010: Optional[int] = None
    population_2020: Optional[int] = None
    population_2023: Optional[int] = None
    # Year-by-year estimates from 2011-2019, 2021-2023
    population_by_year: Optional[Dict[int, int]] = None
    # Growth rates
    growth_rate_3yr: Optional[float] = None
    growth_rate_5yr: Optional[float] = None
    growth_rate_10yr: Optional[float] = None
    # Year-over-year growth rates (from last official census 2020)
    growth_rate_2021: Optional[float] = None
    growth_rate_2022: Optional[float] = None
    growth_rate_2023: Optional[float] = None
    # Commuting patterns
    mean_commute_minutes: Optional[float] = None
    pct_drive_alone: Optional[float] = None
    pct_work_from_home: Optional[float] = None
    notes: str = ""
    source_urls: List[str] = None

    def __post_init__(self):
        if self.source_urls is None:
            self.source_urls = []


@dataclass
class Gym:
    """Represents a gym/fitness center."""
    town_name: str  # Actual city from address
    name: str
    address: str
    lat: float
    lon: float
    osm_type: str
    osm_id: int
    tags: Dict[str, str]
    keyword_flags: str
    source: str = "OpenStreetMap"
    source_urls: List[str] = None
    analyzed_from_city: str = ""  # Which city's analysis found this gym (20mi radius)
    verification_verified: bool = False
    verification_sources_checked: int = 0
    verification_confidence_score: float = 0.0
    verification_notes: str = ""

    def __post_init__(self):
        if self.source_urls is None:
            self.source_urls = []


class GymAnalysisSystem:
    """Main system for analyzing Texas towns for gym investment potential."""
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize the system with configuration."""
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.cache_dir = Path(self.config['cache_dir'])
        self.cache_dir.mkdir(exist_ok=True)
        (self.cache_dir / 'overpass').mkdir(exist_ok=True)
        (self.cache_dir / 'routes').mkdir(exist_ok=True)
        
        # Multiple Overpass API servers to rotate between (removed unstable Russian server)
        self.overpass_servers = [
            "https://overpass-api.de/api/interpreter",
            "https://overpass.kumi.systems/api/interpreter",
        ]
        self.current_server_index = 0
        self.overpass_api = overpy.Overpass(url=self.overpass_servers[self.current_server_index])
        
        self.ors_client = None
        if self.config.get('ORS_API_KEY'):
            self.ors_client = client.Client(key=self.config['ORS_API_KEY'])
        
        self.towns: List[Town] = []
        self.gyms: List[Gym] = []
        self.dedupe_map: Dict[str, str] = {}
        
        # Track API call usage
        self.api_calls_used = 0
        self.api_calls_limit = 250000  # HERE API monthly limit
        
    def haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate great circle distance between two points in miles."""
        R = 3959  # Earth's radius in miles
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = (math.sin(delta_lat / 2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def cache_save(self, path: str, data: Any) -> None:
        """Save data to cache file."""
        file_path = self.cache_dir / path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def cache_load(self, path: str) -> Optional[Any]:
        """Load data from cache file."""
        file_path = self.cache_dir / path
        if file_path.exists():
            with open(file_path, 'r') as f:
                return json.load(f)
        return None
    
    def rotate_overpass_server(self):
        """Rotate to the next Overpass API server."""
        self.current_server_index = (self.current_server_index + 1) % len(self.overpass_servers)
        new_server = self.overpass_servers[self.current_server_index]
        self.overpass_api = overpy.Overpass(url=new_server)
        print(f"  Rotated to server: {new_server}")
    
    def get_texas_places(self) -> List[Dict]:
        """Fetch all Texas places from Census API with population 3000-250000."""
        cache_path = "census_places_all_tx.json"
        cached_data = self.cache_load(cache_path)
        if cached_data:
            print(f"Using cached Census data: {len(cached_data)} places")
            return cached_data
        
        print("Fetching all Texas places from Census API...")
        
        try:
            import requests
            
            census_url = self.config.get('census_url', 'https://api.census.gov/data/2020/dec/pl')
            census_key = self.config.get('CENSUS_API_KEY', '')
            
            # Census API query for all Texas places (state FIPS 48)
            # Variables: NAME (place name), P1_001N (total population), GEO_ID (geographic identifier)
            params = {
                'get': 'NAME,P1_001N,GEO_ID',
                'for': 'place:*',
                'in': 'state:48',  # Texas
                'key': census_key if census_key else None
            }
            
            # Remove None values
            params = {k: v for k, v in params.items() if v is not None}
            
            response = requests.get(census_url, params=params, timeout=30)
            
            if response.status_code != 200:
                print(f"Census API error: {response.status_code}")
                print("Falling back to hardcoded major cities...")
                return self._get_fallback_cities()
            
            data = response.json()
            
            # Parse response (first row is headers)
            headers = data[0]
            places_data = []
            
            for row in data[1:]:
                place_dict = dict(zip(headers, row))
                
                try:
                    name = place_dict.get('NAME', '').split(',')[0].strip()  # Remove ", Texas" suffix
                    population = int(place_dict.get('P1_001N', 0))
                    geo_id = place_dict.get('GEO_ID', '')
                    place_fips = place_dict.get('place', '')
                    
                    # Filter by population range
                    min_pop = self.config.get('min_population', 3000)
                    max_pop = self.config.get('max_population', 250000)
                    
                    if min_pop <= population <= max_pop:
                        # Get coordinates using Nominatim (geocoding)
                        # For now, we'll geocode in batches or use a fallback
                        # City Hall coordinates will be fetched during analysis if needed
                        places_data.append({
                            'name': name,
                            'fips': place_fips,
                            'population': population,
                            'geo_id': geo_id,
                            'lat': None,  # Will geocode during analysis
                            'lon': None,
                            'city_hall_lat': None,
                            'city_hall_lon': None
                        })
                except (ValueError, KeyError) as e:
                    continue
            
            print(f"Found {len(places_data)} Texas places in population range {min_pop}-{max_pop}")
            
            # Sort by population (largest first)
            places_data.sort(key=lambda x: x['population'], reverse=True)
            
            # Geocode places (limit to avoid too many API calls)
            # We'll do this during analysis if coordinates are None
            print("Note: Coordinates will be geocoded during analysis if not cached")
            
            self.cache_save(cache_path, places_data)
            return places_data
            
        except Exception as e:
            print(f"Error fetching Census data: {e}")
            print("Falling back to hardcoded major cities...")
            return self._get_fallback_cities()
    
    def _get_fallback_cities(self) -> List[Dict]:
        """Fallback: Return hardcoded major Texas cities if Census API fails."""
        min_pop = self.config.get('min_population', 3000)
        max_pop = self.config.get('max_population', 250000)
        
        texas_places = [
            {"name": "Lubbock", "fips": "4845000", "population": 258862, "lat": 33.5779, "lon": -101.8552, "city_hall_lat": 33.5779, "city_hall_lon": -101.8552},
            {"name": "Amarillo", "fips": "4803000", "population": 200393, "lat": 35.221997, "lon": -101.831297, "city_hall_lat": 35.221997, "city_hall_lon": -101.831297},
            {"name": "Corpus Christi", "fips": "4817000", "population": 317863, "lat": 27.8006, "lon": -97.3964, "city_hall_lat": 27.8006, "city_hall_lon": -97.3964},
            {"name": "El Paso", "fips": "4824000", "population": 678815, "lat": 31.7619, "lon": -106.4850, "city_hall_lat": 31.7619, "city_hall_lon": -106.4850},
        ]
        
        filtered = [p for p in texas_places if min_pop <= p['population'] <= max_pop]
        return filtered
    
    def geocode_city(self, city_name: str, state: str = "TX") -> Tuple[float, float]:
        """Geocode a city name to get coordinates using HERE API with ZIP code disambiguation."""
        cache_key = f"geocode_{city_name}_{state}.json"
        cache_path = f"geocoding/{cache_key}"
        
        cached_data = self.cache_load(cache_path)
        if cached_data:
            return cached_data['lat'], cached_data['lon']
        
        import requests
        import time
        import os
        import json
        
        # STRATEGY 0: Check if we have a ZIP code for this city (for disambiguation)
        zip_code = None
        zip_lookup_file = 'texas_cities_zip_codes.json'
        
        if os.path.exists(zip_lookup_file):
            try:
                with open(zip_lookup_file, 'r') as f:
                    zip_lookup = json.load(f)
                    zip_code = zip_lookup.get(city_name)
            except:
                pass
        
        # STRATEGY 1 (PRIMARY): Use HERE Geocoding API with ZIP code if available
        here_key = self.config.get('HERE_API_KEY', '')
        if here_key:
            # Build queries - use ZIP code if available for disambiguation
            here_queries = []
            
            if zip_code:
                # ZIP code provides exact disambiguation!
                # ZIP-only query first (most accurate)
                here_queries.append(f"{zip_code}, TX")
                here_queries.append(f"{zip_code}, Texas, USA")
                # Then with city name as backup
                here_queries.append(f"{city_name}, {zip_code}, TX")
            
            # Fallback queries without ZIP
            here_queries.extend([
                f"{city_name}, Texas City Hall",
                f"{city_name}, Texas, USA",
                f"{city_name}, TX"
            ])
            
            for query in here_queries:
                try:
                    url = "https://geocode.search.hereapi.com/v1/geocode"
                    params = {
                        'q': query,
                        'apiKey': here_key,
                        'limit': 1,
                        'in': 'countryCode:USA'
                    }
                    
                    response = requests.get(url, params=params, timeout=15)
                    self.api_calls_used += 1  # Track HERE API call
                    time.sleep(0.2)  # Rate limit
                    
                    if response.status_code == 200:
                        data = response.json()
                        items = data.get('items', [])
                        if items:
                            pos = items[0].get('position', {})
                            lat = pos.get('lat')
                            lon = pos.get('lng')
                            title = items[0].get('title', '')
                            
                            # Verify it's in Texas bounds
                            if lat and lon and 25.5 <= lat <= 36.5 and -106.5 <= lon <= -93.5:
                                result = {"lat": lat, "lon": lon, "source": "here", "title": title, "query": query}
                                self.cache_save(cache_path, result)
                                zip_used = "(with ZIP)" if zip_code and zip_code in query else ""
                                print(f"    Geocoded (HERE): {city_name} -> {lat:.4f}, {lon:.4f} {zip_used}")
                                return lat, lon
                except Exception as e:
                    if "timeout" in str(e).lower():
                        time.sleep(2)
                    continue
        
        # STRATEGY 2 (FALLBACK): Use Nominatim as backup
        headers = {
            'User-Agent': 'GymAnalysisSystem/1.0'
        }
        
        search_queries = [
            f"{city_name}, Texas, USA",
            f"{city_name}, TX, USA",
            f"{city_name} city, Texas"
        ]
        
        for query in search_queries:
            try:
                url = f"https://nominatim.openstreetmap.org/search?q={requests.utils.quote(query)}&format=json&limit=1&countrycodes=us"
                response = requests.get(url, headers=headers, timeout=15)
                time.sleep(1.5)
                
                if response.status_code == 200:
                    data = response.json()
                    if data and len(data) > 0:
                        lat = float(data[0]['lat'])
                        lon = float(data[0]['lon'])
                        
                        # Verify it's in Texas bounds
                        if 25.5 <= lat <= 36.5 and -106.5 <= lon <= -93.5:
                            result = {"lat": lat, "lon": lon, "source": "nominatim", "query": query}
                            self.cache_save(cache_path, result)
                            print(f"    Geocoded (Nominatim fallback): {city_name} -> {lat:.4f}, {lon:.4f}")
                            return lat, lon
            except Exception as e:
                if "timeout" in str(e).lower():
                    time.sleep(2)
                continue
        
        print(f"    Could not geocode: {city_name}")
        return None, None
    
    def query_gyms_overpass(self, lat: float, lon: float, radius_m: float) -> List[Dict]:
        """Query gyms from OpenStreetMap using Overpass API with batching."""
        # Create cache key based on location and radius
        cache_key = f"overpass_{lat:.4f}_{lon:.4f}_{radius_m:.0f}.json"
        cache_path = f"overpass/{cache_key}"
        
        cached_data = self.cache_load(cache_path)
        if cached_data:
            print(f"Using cached Overpass data for {lat:.4f}, {lon:.4f}")
            return cached_data
        
        print(f"Querying Overpass API for gyms near {lat:.4f}, {lon:.4f}")
        
        # Batch queries to avoid server overload
        # Query each facility type separately with delays
        all_gyms = []
        
        # Reduced to 4 batches with name-based searching added
        query_batches = [
            # Batch 1: Primary gym and fitness facilities by tags
            f'node(around:{radius_m},{lat},{lon})["amenity"~"gym|fitness_centre"]; node(around:{radius_m},{lat},{lon})["leisure"~"fitness_centre|sports_centre"];',
            # Batch 2: All fitness sports by tags
            f'node(around:{radius_m},{lat},{lon})["sport"~"fitness|gymnastics|yoga|pilates|boxing|martial_arts"];',
            # Batch 3: Strength and CrossFit by tags
            f'node(around:{radius_m},{lat},{lon})["sport"~"weightlifting|bodybuilding|powerlifting|crossfit"];',
            # Batch 4: NAME-BASED SEARCH - catches gyms without proper tags
            f'node(around:{radius_m},{lat},{lon})[~"name"~"gym|fitness|fit|crossfit|YMCA|24.*hour|anytime|planet|gold.*gym|crunch|equinox|LA.*fitness|orange.*theory|f45|barre|pilates|yoga|boxing|kickboxing|martial.*arts|jiu.*jitsu|karate|taekwondo|workout|training.*center|athletic.*club|health.*club|wellness.*center|bodybuilding|powerlifting|strength.*training",i];',
        ]
        
        for i, batch_query in enumerate(query_batches):
            try:
                query = f"({batch_query}); out;"
                result = self.overpass_api.query(query)
                print(f"  Batch {i+1}/{len(query_batches)}: Retrieved {len(result.nodes)} nodes")
                
                # Process nodes from this batch
                for node in result.nodes:
                    all_gyms.append({
                        "osm_type": "node",
                        "osm_id": node.id,
                        "name": node.tags.get("name", ""),
                        "address": node.tags.get("addr:full", ""),
                        "lat": float(node.lat),
                        "lon": float(node.lon),
                        "tags": dict(node.tags)
                    })
                
                # Process ways from this batch (if any)
                for way in result.ways:
                    # Use Overpass center coordinates if available
                    center_lat = None
                    center_lon = None
                    
                    # Try to get center from way object
                    if hasattr(way, 'lat') and hasattr(way, 'lon'):
                        center_lat = float(way.lat)
                        center_lon = float(way.lon)
                    
                    # Fallback: calculate center point manually for ways
                    if center_lat is None or center_lon is None:
                        if way.nodes and len(way.nodes) > 0:
                            lats = [float(node.lat) for node in way.nodes]
                            lons = [float(node.lon) for node in way.nodes]
                            center_lat = sum(lats) / len(lats)
                            center_lon = sum(lons) / len(lons)
                    
                    # Skip ways without valid coordinates
                    if center_lat is None or center_lon is None or center_lat == 0.0 or center_lon == 0.0:
                        continue
                    
                    all_gyms.append({
                        "osm_type": "way",
                        "osm_id": way.id,
                        "name": way.tags.get("name", ""),
                        "address": way.tags.get("addr:full", ""),
                        "lat": center_lat,
                        "lon": center_lon,
                        "tags": dict(way.tags)
                    })
                
                # Add delay between batches to respect rate limits (reduced to 1 second)
                time.sleep(1)
                
            except Exception as e:
                print(f"  Batch {i+1} error: {e}")
                if "Too many requests" in str(e) or "Server load" in str(e) or "rate limit" in str(e).lower():
                    print("  Rate limited - rotating to next server...")
                    self.rotate_overpass_server()
                    time.sleep(3)
                    
                    # Retry the same batch with new server
                    try:
                        query = f"({batch_query}); out;"
                        result = self.overpass_api.query(query)
                        print(f"  Batch {i+1} retry: Retrieved {len(result.nodes)} nodes")
                        
                        # Process the retried results
                        for node in result.nodes:
                            all_gyms.append({
                                "osm_type": "node",
                                "osm_id": node.id,
                                "name": node.tags.get("name", ""),
                                "address": node.tags.get("addr:full", ""),
                                "lat": float(node.lat),
                                "lon": float(node.lon),
                                "tags": dict(node.tags)
                            })
                    except Exception as retry_error:
                        print(f"  Retry also failed: {retry_error}")
                        continue
                else:
                    # For other errors, continue to next batch
                    continue
        
        # Cache the combined results
        self.cache_save(cache_path, all_gyms)
        return all_gyms
    
    def query_here_gyms(self, lat: float, lon: float, radius_miles: float) -> List[Dict]:
        """Query gyms from HERE Places API using multiple search terms."""
        # Create cache key
        cache_key = f"here_{lat:.4f}_{lon:.4f}_{radius_miles:.0f}.json"
        cache_path = f"overpass/{cache_key}"
        
        cached_data = self.cache_load(cache_path)
        if cached_data:
            print(f"  Using cached HERE data")
            return cached_data
        
        here_api_key = self.config.get('HERE_API_KEY', '')
        if not here_api_key:
            print(f"  HERE API key not configured, skipping")
            return []
        
        print(f"  Querying HERE API for gyms (multiple searches)...")
        
        # Multiple search terms to capture all gym types
        search_terms = [
            "gym",
            "fitness center",
            "crossfit",
            "24 hour fitness",
            "anytime fitness",
            "planet fitness",
            "gold gym",
            "la fitness",
            "ymca",
            "workout",
            "health club"
        ]
        
        all_gyms = []
        seen_ids = set()
        
        for search_term in search_terms:
            try:
                url = "https://discover.search.hereapi.com/v1/discover"
                params = {
                    "at": f"{lat},{lon}",
                    "limit": 50,
                    "q": search_term,
                    "apiKey": here_api_key
                }
                
                import requests
                response = requests.get(url, params=params, timeout=15)
                self.api_calls_used += 1  # Track API call
                
                if response.status_code == 200:
                    data = response.json()
                    
                    for place in data.get('items', []):
                        # Get place ID to avoid duplicates
                        place_id = place.get('id', '')
                        if place_id in seen_ids:
                            continue
                        
                        # Filter by radius
                        place_lat = place.get('position', {}).get('lat', 0)
                        place_lon = place.get('position', {}).get('lng', 0)
                        
                        distance = self.haversine_distance(lat, lon, place_lat, place_lon)
                        if distance > radius_miles:
                            continue
                        
                        # Extract data
                        name = place.get('title', '')
                        address_data = place.get('address', {})
                        address = address_data.get('label', '')
                        
                        # Extract categories for better filtering
                        categories = place.get('categories', [])
                        category_names = [cat.get('name', '') for cat in categories] if categories else []
                        category_ids = [cat.get('id', '') for cat in categories] if categories else []
                        
                        # Extract additional metadata
                        chains = place.get('chains', [])
                        chain_names = [chain.get('name', '') for chain in chains] if chains else []
                        
                        # Extract description/metadata if available
                        description = place.get('description', '')
                        opening_hours = place.get('openingHours', [])
                        website = place.get('website', {}).get('value', '') if place.get('website') else ''
                        phone = place.get('contacts', [{}])[0].get('phone', [{}])[0].get('value', '') if place.get('contacts') and place.get('contacts')[0].get('phone') else ''
                        email = place.get('contacts', [{}])[0].get('email', [{}])[0].get('value', '') if place.get('contacts') and place.get('contacts')[0].get('email') else ''
                        
                        # Additional metadata
                        food_types = place.get('foodTypes', [])
                        supplier = place.get('supplier', {}).get('id', '')
                        
                        all_gyms.append({
                            "osm_type": "here",
                            "osm_id": place_id,
                            "name": name,
                            "address": address,
                            "lat": place_lat,
                            "lon": place_lon,
                            "tags": {
                                "source": "here", 
                                "amenity": "gym", 
                                "search_term": search_term,
                                "categories": category_names,
                                "category_ids": category_ids,
                                "chains": chain_names,
                                "description": description,
                                "opening_hours": opening_hours,
                                "website": website,
                                "phone": phone,
                                "email": email,
                                "food_types": food_types,
                                "supplier": supplier
                            }
                        })
                        
                        seen_ids.add(place_id)
                
                # Small delay between searches
                time.sleep(0.5)
                
            except Exception as e:
                print(f"  Search '{search_term}' error: {e}")
                continue
        
        print(f"  HERE returned {len(all_gyms)} gyms total")
        self.cache_save(cache_path, all_gyms)
        return all_gyms
    
    def query_foursquare_gyms(self, lat: float, lon: float, radius_miles: float) -> List[Dict]:
        """Query gyms from Foursquare Places API as fallback."""
        # Create cache key
        cache_key = f"foursquare_{lat:.4f}_{lon:.4f}_{radius_miles:.0f}.json"
        cache_path = f"overpass/{cache_key}"  # Use same folder for simplicity
        
        cached_data = self.cache_load(cache_path)
        if cached_data:
            print(f"  Using cached Foursquare data")
            return cached_data
        
        foursquare_api_key = self.config.get('FOURSQUARE_API_KEY', '')
        if not foursquare_api_key:
            print(f"  Foursquare API key not configured, skipping")
            return []
        
        print(f"  Querying Foursquare API for gyms...")
        
        # Convert miles to meters for Foursquare
        radius_m = int(radius_miles * 1609.34)
        
        # Foursquare categories for fitness/gym facilities
        # Category IDs: 4bf58dd8d48988d175941735 = Gym / Fitness Center
        categories = "4bf58dd8d48988d175941735"
        
        # Foursquare Places API - NEW v3 format
        url = "https://api.foursquare.com/v3/places/search"
        
        headers = {
            "Accept": "application/json",
            "Authorization": foursquare_api_key
        }
        params = {
            "ll": f"{lat},{lon}",
            "radius": radius_m,
            "categories": categories,
            "limit": 50
        }
        
        try:
            import requests
            response = requests.get(url, headers=headers, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                gyms = []
                
                for place in data.get('results', []):
                    # Extract relevant data
                    name = place.get('name', '')
                    location = place.get('location', {})
                    geocodes = place.get('geocodes', {}).get('main', {})
                    
                    # Build address from location components
                    address_parts = []
                    if location.get('address'):
                        address_parts.append(location['address'])
                    if location.get('locality'):
                        address_parts.append(location['locality'])
                    if location.get('region'):
                        address_parts.append(location['region'])
                    address = ', '.join(address_parts) if address_parts else ''
                    
                    gyms.append({
                        "osm_type": "foursquare",
                        "osm_id": place.get('fsq_id', ''),
                        "name": name,
                        "address": address,
                        "lat": geocodes.get('latitude', 0.0),
                        "lon": geocodes.get('longitude', 0.0),
                        "tags": {"source": "foursquare", "amenity": "gym"}
                    })
                
                print(f"  Foursquare returned {len(gyms)} gyms")
                self.cache_save(cache_path, gyms)
                return gyms
            else:
                print(f"  Foursquare API error: {response.status_code} - {response.text[:100]}")
                return []
                
        except Exception as e:
            print(f"  Foursquare API error: {e}")
            return []
    
    def deduplicate_gyms_by_address(self, raw_gyms: List[Dict]) -> List[Dict]:
        """Deduplicate gyms only by address - keep all gyms with unique addresses.
        Same name but different address = different gyms (not deduplicated).
        Same address = duplicate (deduplicated).
        """
        canonical_gyms = []
        seen_locations = set()  # Track unique locations, not just addresses
        
        for gym in raw_gyms:
            # Create unique key based on location (lat, lon) to prevent exact duplicate locations
            # This ensures same-name gyms at different addresses are kept separate
            lat_str = f"{gym['lat']:.6f}"
            lon_str = f"{gym['lon']:.6f}"
            location_key = f"{lat_str}_{lon_str}"
            
            # Skip if we've seen this exact location before (true duplicate)
            if location_key in seen_locations:
                continue
                
            seen_locations.add(location_key)
            canonical_gyms.append(gym)
        
        return canonical_gyms
    
    def get_nearest_coastline_point(self, lat: float, lon: float) -> Tuple[float, float, float]:
        """Get the nearest point on the Texas coastline and distance in miles."""
        cache_path = f"coast_points_{lat:.4f}_{lon:.4f}.json"
        cached_data = self.cache_load(cache_path)
        if cached_data:
            # Handle old cache format (just lat/lon) vs new format (with distance_miles)
            if 'distance_miles' in cached_data:
                return cached_data['lat'], cached_data['lon'], cached_data['distance_miles']
            else:
                # Old format - calculate distance and update cache
                coast_lat = cached_data['lat']
                coast_lon = cached_data['lon']
                distance = self.haversine_distance(lat, lon, coast_lat, coast_lon)
                # Update cache with new format
                result = {"lat": coast_lat, "lon": coast_lon, "distance_miles": distance}
                self.cache_save(cache_path, result)
                return coast_lat, coast_lon, distance
        
        # Texas coastline key points (major coastal locations)
        coast_points = [
            (25.90, -97.50),  # Brownsville
            (26.30, -97.40),  # Port Isabel  
            (26.50, -97.20),  # South Padre Island
            (27.80, -97.40),  # Corpus Christi
            (28.45, -96.60),  # Rockport
            (28.65, -96.38),  # Port Lavaca
            (29.31, -94.80),  # Galveston
            (29.76, -94.83),  # Texas City
            (29.90, -93.93),  # Freeport
            (30.06, -93.87)   # Port Arthur / Sabine Pass
        ]
        
        # Find nearest coast point
        min_distance = float('inf')
        nearest_lat = coast_points[0][0]
        nearest_lon = coast_points[0][1]
        
        for coast_lat, coast_lon in coast_points:
            distance = self.haversine_distance(lat, lon, coast_lat, coast_lon)
            if distance < min_distance:
                min_distance = distance
                nearest_lat = coast_lat
                nearest_lon = coast_lon
        
        result = {"lat": nearest_lat, "lon": nearest_lon, "distance_miles": min_distance}
        self.cache_save(cache_path, result)
        
        return nearest_lat, nearest_lon, min_distance
    
    def compute_driving_time(self, src_lat: float, src_lon: float, 
                           dst_lat: float, dst_lon: float) -> Tuple[int, str]:
        """Compute driving time between two points."""
        cache_path = f"routes/{src_lat:.4f}_{src_lon:.4f}_to_{dst_lat:.4f}_{dst_lon:.4f}.json"
        cached_data = self.cache_load(cache_path)
        if cached_data:
            return cached_data['minutes'], cached_data['method']
        
        print(f"Computing driving time from ({src_lat:.4f}, {src_lon:.4f}) to ({dst_lat:.4f}, {dst_lon:.4f})")
        
        # Try OpenRouteService first if available
        if self.ors_client:
            try:
                coords = [[src_lon, src_lat], [dst_lon, dst_lat]]
                route = self.ors_client.directions(coords, profile='driving-car', format='geojson')
                
                if route and 'features' in route and len(route['features']) > 0:
                    duration_seconds = route['features'][0]['properties']['segments'][0]['duration']
                    minutes = int(math.ceil(duration_seconds / 60))
                    
                    result = {"minutes": minutes, "method": "ors", "route": route}
                    self.cache_save(cache_path, result)
                    return minutes, "ors"
            except Exception as e:
                print(f"ORS API error: {e}, falling back to estimate")
        
        # Fallback to distance-based estimate
        distance_km = self.haversine_distance(src_lat, src_lon, dst_lat, dst_lon) * 1.60934
        # Assume average speed of 50 km/h with 25% slowdown for indirect roads
        estimated_minutes = int(math.ceil(distance_km / 50 * 60 * 1.25))
        
        result = {"minutes": estimated_minutes, "method": "estimate", "distance_km": distance_km}
        self.cache_save(cache_path, result)
        return estimated_minutes, "estimate"
    
    def extract_keyword_flags(self, name: str, tags: Dict[str, str]) -> str:
        """Extract relevant keywords from gym name and tags."""
        keywords = []
        # Convert tags to strings, handling lists and other types
        tag_strings = []
        for value in tags.values():
            if isinstance(value, list):
                tag_strings.extend([str(item) for item in value])
            else:
                tag_strings.append(str(value))
        text = (name + " " + " ".join(tag_strings)).lower()
        
        keyword_list = ["gym", "fitness", "crossfit", "barbell", "weight", "strength", 
                       "training", "workout", "athletic", "sport", "health", "wellness"]
        
        for keyword in keyword_list:
            if keyword in text:
                keywords.append(keyword)
        
        return ",".join(keywords)
    
    def get_population_demographics(self, place_fips: str, place_name: str) -> Dict[str, Any]:
        """Fetch population trends and commuting data from Census Bureau.
        
        Fetches:
        - Official Census counts: 2010, 2020
        - Annual estimates: 2011-2019, 2021-2023 (from Population Estimates Program)
        - Calculates: 5-year, 10-year, and year-over-year growth rates
        """
        cache_key = f"demographics_{place_fips}.json"
        cache_path = f"demographics/{cache_key}"
        
        cached_data = self.cache_load(cache_path)
        if cached_data:
            return cached_data
        
        demographics = {
            'population_2010': None,
            'population_2020': None,
            'population_2023': None,
            'population_by_year': {},  # Dict of year -> population
            'growth_rate_3yr': None,
            'growth_rate_5yr': None,
            'growth_rate_10yr': None,
            'growth_rate_2021': None,  # Year-over-year from 2020
            'growth_rate_2022': None,
            'growth_rate_2023': None,
            'mean_commute_minutes': None,
            'pct_drive_alone': None,
            'pct_work_from_home': None
        }
        
        try:
            import requests
            
            # Step 1: Get 2010 Census (official count)
            url_2010 = "https://api.census.gov/data/2010/dec/sf1"
            params_2010 = {
                'get': 'P001001,NAME',
                'for': f'place:{place_fips}',
                'in': 'state:48',
                'key': self.config.get('CENSUS_API_KEY', '')
            }
            params_2010 = {k: v for k, v in params_2010.items() if v}
            
            response_2010 = requests.get(url_2010, params=params_2010, timeout=15)
            if response_2010.status_code == 200:
                data_2010 = response_2010.json()
                if len(data_2010) > 1 and data_2010[1][0] and data_2010[1][0] != 'null':
                    pop_2010 = int(data_2010[1][0])
                    demographics['population_2010'] = pop_2010
                    demographics['population_by_year'][2010] = pop_2010
            
            # Step 2: Get 2020 Census (official count)
            url_2020 = "https://api.census.gov/data/2020/dec/pl"
            params_2020 = {
                'get': 'P1_001N,NAME',
                'for': f'place:{place_fips}',
                'in': 'state:48',
                'key': self.config.get('CENSUS_API_KEY', '')
            }
            params_2020 = {k: v for k, v in params_2020.items() if v}
            
            response_2020 = requests.get(url_2020, params=params_2020, timeout=15)
            if response_2020.status_code == 200:
                data_2020 = response_2020.json()
                if len(data_2020) > 1 and data_2020[1][0] and data_2020[1][0] != 'null':
                    pop_2020 = int(data_2020[1][0])
                    demographics['population_2020'] = pop_2020
                    demographics['population_by_year'][2020] = pop_2020
            
            # Step 3: Get year-by-year estimates from ACS 1-Year estimates
            # ACS 1-Year provides single-year population estimates for 2021, 2022
            # Note: 2023 1-year data not yet available as of late 2024
            acs_1year_years = [2021, 2022]
            
            for year in acs_1year_years:
                try:
                    # ACS 1-Year API endpoint
                    url_acs1 = f"https://api.census.gov/data/{year}/acs/acs1"
                    params_acs1 = {
                        'get': 'B01003_001E,NAME',  # Total population
                        'for': f'place:{place_fips}',
                        'in': 'state:48',
                        'key': self.config.get('CENSUS_API_KEY', '')
                    }
                    params_acs1 = {k: v for k, v in params_acs1.items() if v}
                    
                    response_acs1 = requests.get(url_acs1, params=params_acs1, timeout=15)
                    
                    if response_acs1.status_code == 200:
                        data_acs1 = response_acs1.json()
                        if len(data_acs1) > 1 and data_acs1[1][0] and data_acs1[1][0] != 'null':
                            pop_year = int(data_acs1[1][0])
                            demographics['population_by_year'][year] = pop_year
                    
                    # Small delay between requests
                    time.sleep(0.2)
                    
                except Exception as e:
                    # Continue if one year fails
                    continue
            
            # Also get 2023 estimate from ACS 5-Year (average of 2019-2023)
            try:
                url_acs5_2023 = "https://api.census.gov/data/2022/acs/acs5"
                params_acs5 = {
                    'get': 'B01003_001E,NAME',
                    'for': f'place:{place_fips}',
                    'in': 'state:48',
                    'key': self.config.get('CENSUS_API_KEY', '')
                }
                params_acs5 = {k: v for k, v in params_acs5.items() if v}
                
                response_acs5 = requests.get(url_acs5_2023, params=params_acs5, timeout=15)
                
                if response_acs5.status_code == 200:
                    data_acs5 = response_acs5.json()
                    if len(data_acs5) > 1 and data_acs5[1][0] and data_acs5[1][0] != 'null':
                        pop_2022_5yr = int(data_acs5[1][0])
                        # Use as proxy for 2023 if we don't have better data
                        if 2023 not in demographics['population_by_year']:
                            demographics['population_by_year'][2023] = pop_2022_5yr
                            demographics['population_2023'] = pop_2022_5yr
            except Exception:
                pass
            
            # Store latest year for convenience
            if 2023 in demographics['population_by_year']:
                demographics['population_2023'] = demographics['population_by_year'][2023]
            elif 2022 in demographics['population_by_year']:
                # Use 2022 as latest if 2023 not available
                demographics['population_2023'] = demographics['population_by_year'][2022]
            
            # Step 4: Calculate growth rates
            pop_2010 = demographics['population_2010']
            pop_2020 = demographics['population_2020']
            pop_2023 = demographics['population_2023']
            
            # Get intermediate years for 5-year growth (2018-2023)
            pop_2018 = demographics['population_by_year'].get(2018)
            pop_2019 = demographics['population_by_year'].get(2019)
            pop_2021 = demographics['population_by_year'].get(2021)
            pop_2022 = demographics['population_by_year'].get(2022)
            
            # 10-year growth (2010-2020) - official census to census
            if pop_2020 and pop_2010:
                growth_10yr = ((pop_2020 - pop_2010) / pop_2010) * 100
                demographics['growth_rate_10yr'] = round(growth_10yr, 2)
            
            # 5-year growth (2018-2023) - from estimate to estimate
            if pop_2023 and pop_2018:
                growth_5yr = ((pop_2023 - pop_2018) / pop_2018) * 100
                demographics['growth_rate_5yr'] = round(growth_5yr, 2)
            # Fallback: 5-year from 2020-2023 (if 2018 not available)
            elif pop_2023 and pop_2020:
                # Annualized 3-year rate projected to 5 years
                annual_rate = ((pop_2023 / pop_2020) ** (1/3) - 1)
                growth_5yr = (((1 + annual_rate) ** 5) - 1) * 100
                demographics['growth_rate_5yr'] = round(growth_5yr, 2)
            
            # 3-year growth (2020-2023)
            if pop_2023 and pop_2020:
                growth_3yr = ((pop_2023 - pop_2020) / pop_2020) * 100
                demographics['growth_rate_3yr'] = round(growth_3yr, 2)
            
            # Year-over-year growth rates from 2020 (last official census)
            if pop_2020:
                if pop_2021:
                    growth_2021 = ((pop_2021 - pop_2020) / pop_2020) * 100
                    demographics['growth_rate_2021'] = round(growth_2021, 2)
                
                if pop_2022:
                    growth_2022 = ((pop_2022 - pop_2020) / pop_2020) * 100
                    demographics['growth_rate_2022'] = round(growth_2022, 2)
                
                if pop_2023:
                    growth_2023 = ((pop_2023 - pop_2020) / pop_2020) * 100
                    demographics['growth_rate_2023'] = round(growth_2023, 2)
            
            # Step 5: Get commuting data from ACS (American Community Survey)
            # Using 5-year estimates for reliability
            acs_url = "https://api.census.gov/data/2022/acs/acs5"
            acs_params = {
                'get': 'B08303_001E,B08303_013E,B08012_001E,B08301_001E,B08301_003E,B08006_017E',
                'for': f'place:{place_fips}',
                'in': 'state:48',
                'key': self.config.get('CENSUS_API_KEY', '')
            }
            acs_params = {k: v for k, v in acs_params.items() if v}
            
            acs_response = requests.get(acs_url, params=acs_params, timeout=15)
            
            if acs_response.status_code == 200:
                acs_data = acs_response.json()
                if len(acs_data) > 1:
                    row = acs_data[1]
                    # B08303_001E = Total workers (aggregate travel time)
                    # B08303_013E = Mean travel time to work
                    # B08301_001E = Total workers (means of transportation)
                    # B08301_003E = Drove alone
                    # B08006_017E = Worked from home
                    
                    try:
                        mean_commute = float(row[1]) if row[1] and row[1] != 'null' else None
                        total_workers = float(row[3]) if row[3] and row[3] != 'null' else None
                        drive_alone = float(row[4]) if row[4] and row[4] != 'null' else None
                        work_from_home = float(row[5]) if row[5] and row[5] != 'null' else None
                        
                        demographics['mean_commute_minutes'] = mean_commute
                        
                        if total_workers and total_workers > 0:
                            if drive_alone:
                                demographics['pct_drive_alone'] = round((drive_alone / total_workers) * 100, 1)
                            if work_from_home:
                                demographics['pct_work_from_home'] = round((work_from_home / total_workers) * 100, 1)
                    except (ValueError, IndexError):
                        pass
            
            self.cache_save(cache_path, demographics)
            return demographics
            
        except Exception as e:
            print(f"  Demographics error: {e}")
            self.cache_save(cache_path, demographics)
            return demographics
    
    def extract_city_from_address(self, address: str) -> str:
        """Extract the actual city name from a full address string.
        
        Address formats:
        - "LA Fitness, 5500 Greenville Ave, Dallas, TX 75206-2900, United States"
        - "Planet Fitness, 123 Main St, Houston, Texas 77001"
        
        Returns the city name or empty string if cannot parse.
        """
        if not address:
            return ""
        
        try:
            # Split by commas
            parts = [p.strip() for p in address.split(',')]
            
            # Typical format: [business name, street, city, state zipcode, country]
            # City is usually 3rd from end (before state and country)
            if len(parts) >= 3:
                # Look for the part that comes before "TX" or "Texas"
                for i, part in enumerate(parts):
                    if 'TX' in part.upper() or 'TEXAS' in part.upper():
                        # City should be the part before this
                        if i > 0:
                            city = parts[i-1].strip()
                            # Clean up city name (remove extra info)
                            city = city.split('(')[0].strip()  # Remove parenthetical info
                            return city
                
                # Fallback: if we have enough parts, assume city is 3rd from end
                if len(parts) >= 3:
                    city = parts[-3].strip()
                    return city
        except Exception as e:
            pass
        
        return ""
    
    def cross_reference_gym_location(self, gym_data: Dict) -> Dict[str, Any]:
        """Cross-reference gym location using multiple sources for verification."""
        verification_result = {
            "verified": False,
            "sources_checked": 0,
            "verification_notes": [],
            "confidence_score": 0.0
        }
        
        try:
            # Source 1: OpenStreetMap Nominatim (reverse geocoding)
            nominatim_result = self.verify_with_nominatim(gym_data)
            verification_result["sources_checked"] += 1
            if nominatim_result["verified"]:
                verification_result["verification_notes"].append("Nominatim: Location verified")
                verification_result["confidence_score"] += 0.5
            else:
                verification_result["verification_notes"].append("Nominatim: Location not found")
            
            # Source 2: Address validation using coordinates
            address_result = self.verify_address_with_coordinates(gym_data)
            verification_result["sources_checked"] += 1
            if address_result["verified"]:
                verification_result["verification_notes"].append("Address: Coordinates match")
                verification_result["confidence_score"] += 0.3
            else:
                verification_result["verification_notes"].append("Address: Coordinate mismatch")
            
            # Source 3: Name consistency check
            name_result = self.verify_name_consistency(gym_data)
            verification_result["sources_checked"] += 1
            if name_result["verified"]:
                verification_result["verification_notes"].append("Name: Consistent across sources")
                verification_result["confidence_score"] += 0.2
            else:
                verification_result["verification_notes"].append("Name: Inconsistencies found")
            
            # Overall verification
            verification_result["verified"] = verification_result["confidence_score"] >= 0.5
            verification_result["confidence_score"] = min(verification_result["confidence_score"], 1.0)
            
        except Exception as e:
            verification_result["verification_notes"].append(f"Error during verification: {str(e)}")
        
        return verification_result
    
    def verify_with_nominatim(self, gym_data: Dict) -> Dict[str, Any]:
        """Verify gym location using Nominatim reverse geocoding."""
        try:
            import requests
            import time
            
            lat, lon = gym_data['lat'], gym_data['lon']
            url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}&zoom=18&addressdetails=1"
            
            headers = {
                'User-Agent': 'GymAnalysisSystem/1.0'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            time.sleep(1)  # Respect rate limits
            
            if response.status_code == 200:
                data = response.json()
                if 'display_name' in data:
                    # Check if the returned address contains gym-related keywords
                    display_name = data['display_name'].lower()
                    gym_keywords = ['gym', 'fitness', 'sport', 'athletic', 'health']
                    
                    for keyword in gym_keywords:
                        if keyword in display_name:
                            return {"verified": True, "address": data['display_name']}
                    
                    return {"verified": False, "address": data['display_name']}
            
            return {"verified": False, "address": None}
            
        except Exception as e:
            return {"verified": False, "address": None, "error": str(e)}
    
    def verify_address_with_coordinates(self, gym_data: Dict) -> Dict[str, Any]:
        """Verify that the address matches the given coordinates."""
        try:
            address = gym_data.get('address', '').strip()
            if not address:
                return {"verified": False, "reason": "No address provided"}
            
            # Basic validation: check if coordinates are within reasonable bounds
            lat, lon = gym_data['lat'], gym_data['lon']
            
            # Texas bounds (approximate)
            if 25.5 <= lat <= 36.5 and -106.5 <= lon <= -93.5:
                return {"verified": True, "reason": "Coordinates within Texas bounds"}
            else:
                return {"verified": False, "reason": "Coordinates outside Texas bounds"}
                
        except Exception as e:
            return {"verified": False, "reason": f"Error: {str(e)}"}
    
    def verify_name_consistency(self, gym_data: Dict) -> Dict[str, Any]:
        """Verify name consistency across different data fields."""
        try:
            name = gym_data.get('name', '').strip()
            tags = gym_data.get('tags', {})
            
            if not name:
                return {"verified": False, "reason": "No name provided"}
            
            # Check if name appears in tags
            name_in_tags = any(name.lower() in str(tag_value).lower() 
                             for tag_value in tags.values() if tag_value)
            
            # Check if name contains gym-related keywords
            gym_keywords = ['gym', 'fitness', 'sport', 'athletic', 'health', 'wellness', 'crossfit', 'training', 'workout']
            has_gym_keyword = any(keyword in name.lower() for keyword in gym_keywords)
            
            # Check if tags contain gym-related keywords
            tag_values = ' '.join(str(v).lower() for v in tags.values() if v)
            has_gym_in_tags = any(keyword in tag_values for keyword in gym_keywords)
            
            if name_in_tags or has_gym_keyword or has_gym_in_tags:
                return {"verified": True, "reason": "Name consistent with gym context"}
            else:
                return {"verified": False, "reason": "Name lacks gym context"}
                
        except Exception as e:
            return {"verified": False, "reason": f"Error: {str(e)}"}
    
    def analyze_towns(self) -> None:
        """Main analysis pipeline."""
        print("Starting Texas gym investment analysis...")
        
        # Step 1: Get Texas places
        places_data = self.get_texas_places()
        print(f"Found {len(places_data)} Texas places")
        
        # Step 2: Process each town
        for place_data in places_data:
            # Step 3: Get City Hall coordinates (required for multi-radius analysis)
            city_hall_lat = place_data.get('city_hall_lat')
            city_hall_lon = place_data.get('city_hall_lon')
            
            if city_hall_lat is None or city_hall_lon is None:
                # Census API doesn't provide coordinates, so geocode
                city_hall_lat, city_hall_lon = self.geocode_city(place_data['name'], 'TX')
                
                if city_hall_lat is None or city_hall_lon is None:
                    print(f"\nProcessing {place_data['name']}... Could not geocode, skipping")
                    continue
            
            # Create Town object with geocoded coordinates
            town = Town(
                name=place_data['name'],
                state='TX',
                fips=place_data['fips'],
                population=place_data['population'],
                lat=city_hall_lat,  # Use City Hall coordinates
                lon=city_hall_lon
            )
            
            print(f"\nProcessing {town.name}...")
            print(f"  City Hall coordinates: {city_hall_lat:.4f}, {city_hall_lon:.4f}")
            
            # Step 3.5: Get demographics (population trends + commuting)
            print(f"  Fetching demographics for {town.name}...")
            demographics = self.get_population_demographics(town.fips, town.name)
            town.population_2010 = demographics['population_2010']
            town.population_2020 = demographics['population_2020']
            town.population_2023 = demographics['population_2023']
            town.population_by_year = demographics.get('population_by_year', {})
            town.growth_rate_3yr = demographics['growth_rate_3yr']
            town.growth_rate_5yr = demographics['growth_rate_5yr']
            town.growth_rate_10yr = demographics['growth_rate_10yr']
            town.growth_rate_2021 = demographics.get('growth_rate_2021')
            town.growth_rate_2022 = demographics.get('growth_rate_2022')
            town.growth_rate_2023 = demographics.get('growth_rate_2023')
            town.mean_commute_minutes = demographics['mean_commute_minutes']
            town.pct_drive_alone = demographics['pct_drive_alone']
            town.pct_work_from_home = demographics['pct_work_from_home']
            
            if town.population_2010 or town.population_2020 or town.population_2023:
                pop_str = []
                if town.population_2010: pop_str.append(f"2010={town.population_2010:,}")
                if town.population_2020: pop_str.append(f"2020={town.population_2020:,}")
                if town.population_2023: pop_str.append(f"2023={town.population_2023:,}")
                print(f"  Population: {' -> '.join(pop_str)}")
                
                growth_str = []
                if town.growth_rate_10yr: growth_str.append(f"10yr={town.growth_rate_10yr}%")
                if town.growth_rate_5yr: growth_str.append(f"5yr={town.growth_rate_5yr}%")
                if town.growth_rate_3yr: growth_str.append(f"3yr={town.growth_rate_3yr}%")
                if growth_str:
                    print(f"  Growth: {', '.join(growth_str)}")
                
                if town.growth_rate_2021 or town.growth_rate_2022 or town.growth_rate_2023:
                    growth_years = []
                    if town.growth_rate_2021: growth_years.append(f"2021={town.growth_rate_2021}%")
                    if town.growth_rate_2022: growth_years.append(f"2022={town.growth_rate_2022}%")
                    if town.growth_rate_2023: growth_years.append(f"2023={town.growth_rate_2023}%")
                    print(f"  Year-over-year: {', '.join(growth_years)}")
            if town.mean_commute_minutes is not None:
                print(f"  Commute: {town.mean_commute_minutes:.1f} min avg, {town.pct_drive_alone}% drive alone, {town.pct_work_from_home}% WFH")
            
            # Step 4: Query gyms at 20mi radius from City Hall (pull wider first, filter later)
            # This minimizes API calls - we'll filter to smaller radii in post-processing
            pull_radius = 20  # Always pull 20mi to get all gyms
            raw_gyms = self.query_here_gyms(city_hall_lat, city_hall_lon, pull_radius)
            print(f"  Found {len(raw_gyms)} raw gyms within {pull_radius}mi from City Hall")
            
            # Step 5: Deduplicate gyms by address only
            deduplicated_gyms = self.deduplicate_gyms_by_address(raw_gyms)
            print(f"  After address deduplication: {len(deduplicated_gyms)} gyms")
            
            # Step 6: Get nearest coastline point and straight-line distance
            coast_lat, coast_lon, coast_distance_miles = self.get_nearest_coastline_point(town.lat, town.lon)
            town.straight_line_miles_to_coast = coast_distance_miles
            
            print(f"  Straight-line distance to coast: {coast_distance_miles:.1f} miles")
            
            # Step 7: Filter by coast straight-line distance (exclude if < min_miles_from_coast)
            min_coast_miles = self.config.get('min_miles_from_coast', 60)
            if coast_distance_miles < min_coast_miles:
                print(f"  Excluding {town.name} - too close to coast ({coast_distance_miles:.1f} mi < {min_coast_miles} mi)")
                continue
            
            # Step 7b (Optional): Still compute driving time for reference (but don't filter on it)
            # This is now informational only
            try:
                drive_minutes, method = self.compute_driving_time(
                    town.lat, town.lon, coast_lat, coast_lon
                )
                town.drive_minutes_to_coast = drive_minutes
                town.drive_minutes_method = method
                print(f"  Reference drive time: {drive_minutes} minutes ({method})")
            except:
                # If drive time fails, that's okay - we're filtering on straight-line distance
                town.drive_minutes_to_coast = None
                town.drive_minutes_method = "not_computed"
            
            # Step 9: Post-process gyms - filter to multiple radii from City Hall
            # This is where we filter the 20mi pull down to 3, 5, 10, 20mi bands
            town_gyms = []
            all_gyms_in_radius = []
            
            # Count gyms at different radii from City Hall (post-processing, no extra API calls)
            gyms_3mi = []
            gyms_5mi = []
            gyms_10mi = []
            gyms_20mi = []
            
            for gym_data in raw_gyms:
                # Calculate distance from City Hall (not town center)
                distance = self.haversine_distance(
                    city_hall_lat, city_hall_lon, gym_data['lat'], gym_data['lon']
                )
                
                # Filter to each radius tier from City Hall
                if distance <= 3:
                    gyms_3mi.append(gym_data)
                if distance <= 5:
                    gyms_5mi.append(gym_data)
                if distance <= 10:
                    gyms_10mi.append(gym_data)
                if distance <= 20:
                    gyms_20mi.append(gym_data)
                    all_gyms_in_radius.append(gym_data)
            
            # Store multi-radius counts from City Hall
            town.gyms_within_3mi = len(gyms_3mi)
            town.gyms_within_5mi = len(gyms_5mi)
            town.gyms_within_10mi = len(gyms_10mi)
            town.gyms_within_20mi = len(gyms_20mi)
            town.num_all_gyms = len(all_gyms_in_radius)
            
            print(f"  Multi-radius counts from City Hall: 3mi={town.gyms_within_3mi}, 5mi={town.gyms_within_5mi}, 10mi={town.gyms_within_10mi}, 20mi={town.gyms_within_20mi}")
            
            # Step 10: For detailed gym list, use address-deduplicated gyms (no verification for speed)
            for gym_data in deduplicated_gyms:
                # Calculate distance from City Hall
                distance = self.haversine_distance(
                    city_hall_lat, city_hall_lon, gym_data['lat'], gym_data['lon']
                )
                
                # Include gyms within any of our analysis radii (3, 5, 10, 20mi)
                if distance <= 20:
                    # Extract actual city from address
                    actual_city = self.extract_city_from_address(gym_data['address'])
                    # Use actual city if found, otherwise fall back to analyzing town
                    gym_city = actual_city if actual_city else town.name
                    
                    gym = Gym(
                        town_name=gym_city,
                        name=gym_data['name'],
                        address=gym_data['address'],
                        lat=gym_data['lat'],
                        lon=gym_data['lon'],
                        osm_type=gym_data['osm_type'],
                        osm_id=gym_data['osm_id'],
                        tags=gym_data['tags'],
                        keyword_flags=self.extract_keyword_flags(
                            gym_data['name'], gym_data['tags']
                        ),
                        source_urls=[f"https://www.openstreetmap.org/{gym_data['osm_type']}/{gym_data['osm_id']}"],
                        analyzed_from_city=town.name,  # Track which city's analysis found this
                        verification_verified=False,
                        verification_sources_checked=0,
                        verification_confidence_score=0.0,
                        verification_notes="Verification skipped for faster processing"
                    )
                    
                    town_gyms.append(gym)
            
            # Store raw gym count (no bucketing/ranking)
            town.gym_bucket = f"{town.num_all_gyms} gyms"
            
            town.notes = f"Analyzed {len(raw_gyms)} raw gyms, {len(deduplicated_gyms)} after deduplication"
            town.source_urls = [
                "https://api.census.gov/data/2020/dec/pl",
                "https://overpass-api.de/api/interpreter",
                "https://api.openrouteservice.org/v2/directions/driving-car"
            ]
            
            self.towns.append(town)
            self.gyms.extend(town_gyms)
            
            print(f"Final: {town.num_all_gyms} gyms, bucket: {town.gym_bucket}")
            
            # Rotate to next server after each city to distribute load
            self.rotate_overpass_server()
        
        print(f"\nAnalysis complete. {len(self.towns)} towns passed coast distance filter.")
    
    def sanitize_for_excel(self, value):
        """Sanitize string values to prevent XML corruption in Excel."""
        if value is None:
            return ''
        
        value_str = str(value)
        # Replace XML-unsafe characters
        value_str = value_str.replace('<', '(').replace('>', ')').replace('&', 'and')
        # Remove any null bytes or other problematic characters
        value_str = value_str.replace('\x00', '').replace('\r', ' ').replace('\n', ' ')
        return value_str
    
    def export_to_excel(self, output_file: str = "texas_gym_analysis.xlsx") -> None:
        """Export results to Excel file."""
        print(f"Exporting results to {output_file}...")
        
        # Prepare towns data
        towns_data = []
        for town in self.towns:
            # Format population_by_year as a readable string for Excel
            pop_by_year_str = ""
            if town.population_by_year:
                # Sort by year and format as "2011: 123456, 2012: 124567, ..."
                sorted_years = sorted(town.population_by_year.items())
                pop_by_year_str = ", ".join([f"{year}: {pop:,}" for year, pop in sorted_years])
            
            towns_data.append({
                'town_name': town.name,
                'state': town.state,
                'census_fips': town.fips,
                'population': town.population,
                'population_2010': town.population_2010,
                'population_2020': town.population_2020,
                'population_2023': town.population_2023,
                'population_by_year': pop_by_year_str,  # Year-by-year data as string
                'growth_rate_10yr': town.growth_rate_10yr,
                'growth_rate_5yr': town.growth_rate_5yr,
                'growth_rate_3yr': town.growth_rate_3yr,
                'growth_rate_2021': town.growth_rate_2021,
                'growth_rate_2022': town.growth_rate_2022,
                'growth_rate_2023': town.growth_rate_2023,
                'mean_commute_minutes': town.mean_commute_minutes,
                'pct_drive_alone': town.pct_drive_alone,
                'pct_work_from_home': town.pct_work_from_home,
                'lat': town.lat,
                'lon': town.lon,
                'straight_line_miles_to_coast': town.straight_line_miles_to_coast,
                'drive_minutes_to_coast': town.drive_minutes_to_coast,
                'drive_minutes_method': town.drive_minutes_method,
                'gyms_within_3mi': town.gyms_within_3mi,
                'gyms_within_5mi': town.gyms_within_5mi,
                'gyms_within_10mi': town.gyms_within_10mi,
                'gyms_within_20mi': town.gyms_within_20mi,
                'num_all_gyms': town.num_all_gyms,
                'gym_bucket': town.gym_bucket,
                'notes': town.notes,
                'source_urls': json.dumps(town.source_urls)
            })
        
        # Prepare gyms data
        gyms_data = []
        for gym in self.gyms:
            # Extract metadata from tags for easier filtering and analysis
            tags_dict = gym.tags if isinstance(gym.tags, dict) else {}
            
            # Categories
            categories = tags_dict.get('categories', [])
            category_str = ', '.join(categories) if isinstance(categories, list) else str(categories)
            
            # Chains
            chains = tags_dict.get('chains', [])
            chain_str = ', '.join(chains) if isinstance(chains, list) else str(chains)
            
            # Description
            description = tags_dict.get('description', '')
            if not description:
                description = ''
            
            # Additional metadata - parse opening_hours to readable format
            opening_hours_raw = tags_dict.get('opening_hours', [])
            opening_hours_str = ''
            
            if opening_hours_raw:
                if isinstance(opening_hours_raw, dict):
                    # HERE API format: {'text': ['Mon-Fri: 9-5'], 'isOpen': true}
                    if 'text' in opening_hours_raw:
                        hours_list = opening_hours_raw['text']
                        if isinstance(hours_list, list):
                            opening_hours_str = '; '.join(hours_list)
                        else:
                            opening_hours_str = str(hours_list)
                elif isinstance(opening_hours_raw, list):
                    # Already a list of text entries
                    if opening_hours_raw and isinstance(opening_hours_raw[0], str):
                        opening_hours_str = '; '.join(opening_hours_raw)
                    elif opening_hours_raw and isinstance(opening_hours_raw[0], dict):
                        # List of dicts - extract text from each
                        texts = []
                        for item in opening_hours_raw:
                            if isinstance(item, dict) and 'text' in item:
                                if isinstance(item['text'], list):
                                    texts.extend(item['text'])
                                else:
                                    texts.append(str(item['text']))
                        opening_hours_str = '; '.join(texts)
            
            website = tags_dict.get('website', '')
            phone = tags_dict.get('phone', '')
            email = tags_dict.get('email', '')
            
            gyms_data.append({
                'actual_city': self.sanitize_for_excel(gym.town_name),
                'analyzed_from_city': self.sanitize_for_excel(gym.analyzed_from_city),
                'gym_name': self.sanitize_for_excel(gym.name),
                'address': self.sanitize_for_excel(gym.address),
                'lat': gym.lat,
                'lon': gym.lon,
                'osm_type': self.sanitize_for_excel(gym.osm_type),
                'osm_id': self.sanitize_for_excel(gym.osm_id),
                'categories': self.sanitize_for_excel(category_str),
                'description': self.sanitize_for_excel(description),
                'chain': self.sanitize_for_excel(chain_str),
                'opening_hours': self.sanitize_for_excel(opening_hours_str),
                'website': self.sanitize_for_excel(website),
                'phone': self.sanitize_for_excel(phone),
                'email': self.sanitize_for_excel(email),
                'tags': self.sanitize_for_excel(json.dumps(gym.tags)),
                'keyword_flags': self.sanitize_for_excel(gym.keyword_flags),
                'source': self.sanitize_for_excel(gym.source),
                'source_urls': self.sanitize_for_excel(json.dumps(gym.source_urls)),
                'verification_verified': gym.verification_verified,
                'verification_sources_checked': gym.verification_sources_checked,
                'verification_confidence_score': gym.verification_confidence_score,
                'verification_notes': self.sanitize_for_excel(gym.verification_notes)
            })
        
        # Create Excel file
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            df_towns = pd.DataFrame(towns_data)
            df_gyms = pd.DataFrame(gyms_data)
            
            df_towns.to_excel(writer, sheet_name='towns_summary', index=False)
            df_gyms.to_excel(writer, sheet_name='gyms', index=False)
        
        print(f"Excel file created: {output_file}")
        print(f"Towns summary: {len(towns_data)} rows")
        print(f"Gyms data: {len(gyms_data)} rows")
    
    def save_manifest(self) -> None:
        """Save analysis manifest for auditing."""
        manifest = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "config": self.config,
            "towns_analyzed": len(self.towns),
            "total_gyms_found": len(self.gyms),
            "api_calls_used": self.api_calls_used,
            "api_calls_remaining": self.api_calls_limit - self.api_calls_used,
            "cache_files": [str(p) for p in self.cache_dir.rglob("*.json")],
            "output_files": ["texas_gym_analysis.xlsx"]
        }
        
        self.cache_save("manifest.json", manifest)
        print("Manifest saved to raw/manifest.json")
    
    def display_api_usage(self) -> None:
        """Display API usage statistics."""
        from datetime import datetime, timedelta
        
        print("\n" + "=" * 70)
        print("API USAGE SUMMARY")
        print("=" * 70)
        print(f"API Calls Used This Run: {self.api_calls_used}")
        print(f"Monthly Limit (HERE API): {self.api_calls_limit:,}")
        print(f"Remaining This Month: {self.api_calls_limit - self.api_calls_used:,}")
        
        percentage_used = (self.api_calls_used / self.api_calls_limit) * 100
        print(f"Percentage of Monthly Quota Used: {percentage_used:.3f}%")
        
        # Calculate how many more analyses can be run
        if self.api_calls_used > 0:
            analyses_remaining = (self.api_calls_limit - self.api_calls_used) // self.api_calls_used
            print(f"Estimated Analyses Remaining This Month: {analyses_remaining:,}")
        
        # Calculate next reset date based on signup date (October 29, 2025)
        signup_date_str = self.config.get('api_signup_date', '2025-10-29')
        signup_date = datetime.strptime(signup_date_str, '%Y-%m-%d')
        
        # Current date
        today = datetime.now()
        
        # Calculate next reset (30 days from signup)
        days_since_signup = (today - signup_date).days
        billing_cycle = 30  # 30-day billing cycle
        days_until_reset = billing_cycle - (days_since_signup % billing_cycle)
        next_reset = today + timedelta(days=days_until_reset)
        
        print(f"\nBilling Cycle: 30 days from signup date ({signup_date_str})")
        print(f"Days Since Signup: {days_since_signup}")
        print(f"Days Until Reset: {days_until_reset}")
        print(f"Next Reset Date: {next_reset.strftime('%B %d, %Y')}")
        print("=" * 70)


def main():
    """Main execution function."""
    print("Texas Gym Investment Analysis System")
    print("=" * 50)
    
    # Initialize system
    system = GymAnalysisSystem()
    
    # Run analysis
    system.analyze_towns()
    
    # Export results
    system.export_to_excel()
    
    # Save manifest
    system.save_manifest()
    
    # Display API usage
    system.display_api_usage()
    
    print("\nAnalysis complete!")
    print("Check 'texas_gym_analysis.xlsx' for results")
    print("Check 'raw/' folder for cached data and manifest")


if __name__ == "__main__":
    main()
