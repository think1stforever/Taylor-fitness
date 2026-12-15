#!/usr/bin/env python3
"""
Test script to verify Foursquare API setup
"""

import json
import requests


def test_foursquare_api_key():
    """Test if the Foursquare API key works."""
    
    # Load config
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"Error loading config.json: {e}")
        return False
    
    api_key = config.get('FOURSQUARE_API_KEY', '')
    
    if not api_key:
        print("\n" + "="*60)
        print("FOURSQUARE API KEY NOT FOUND!")
        print("="*60)
        print("\nTo get your API key:")
        print("1. Go to: https://foursquare.com/developers/signup")
        print("2. Sign up and create a project")
        print("3. Copy your Places API key")
        print("4. Add it to config.json:")
        print('   "FOURSQUARE_API_KEY": "fsq3YOUR_KEY_HERE"')
        print("\nSee FOURSQUARE_SETUP.md for detailed instructions.")
        return False
    
    print("\n" + "="*60)
    print("TESTING FOURSQUARE API")
    print("="*60)
    print(f"API Key found: {api_key[:20]}...")
    
    # Test with Lubbock coordinates
    lat = 33.5779
    lon = -101.8552
    
    url = "https://api.foursquare.com/v3/places/search"
    headers = {
        "Accept": "application/json",
        "Authorization": api_key
    }
    params = {
        "ll": f"{lat},{lon}",
        "radius": 32187,  # 20 miles in meters
        "categories": "4bf58dd8d48988d175941735",  # Gym category
        "limit": 50
    }
    
    try:
        print(f"\nTesting search near Lubbock ({lat}, {lon})...")
        response = requests.get(url, headers=headers, params=params, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            results = data.get('results', [])
            print(f"\nSuccess! Found {len(results)} gyms")
            
            if results:
                print("\nSample gyms found:")
                for i, place in enumerate(results[:5], 1):
                    name = place.get('name', 'Unknown')
                    location = place.get('location', {})
                    address = location.get('address', 'No address')
                    print(f"  {i}. {name}")
                    if address != 'No address':
                        print(f"     {address}")
            
            print("\n+ Foursquare API is working correctly!")
            print(f"+ Total gyms found: {len(results)}")
            return True
            
        elif response.status_code == 401:
            print(f"\nX Error: Invalid API key (401)")
            print("Check that you copied the key correctly from Foursquare dashboard.")
            return False
            
        else:
            print(f"\nX Error: API returned status {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"\nX Error testing API: {e}")
        return False


if __name__ == "__main__":
    success = test_foursquare_api_key()
    
    if success:
        print("\n" + "="*60)
        print("You're ready to run the full analysis!")
        print("="*60)
        print("\nRun: python gym_analysis.py")
    else:
        print("\n" + "="*60)
        print("Please configure your Foursquare API key first.")
        print("="*60)
