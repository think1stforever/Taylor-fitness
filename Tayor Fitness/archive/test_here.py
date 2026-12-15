#!/usr/bin/env python3
"""
Test script to verify HERE API setup
"""

import json
import requests


def test_here_api():
    """Test if the HERE API key works."""
    
    # Load config
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    api_key = config.get('HERE_API_KEY', '')
    
    if not api_key:
        print("X HERE API key not found in config.json")
        return False
    
    print("="*60)
    print("TESTING HERE API")
    print("="*60)
    print(f"API Key found: {api_key[:20]}...")
    
    # Test with Lubbock coordinates
    lat = 33.5779
    lon = -101.8552
    
    # Test with just "gym" search
    url = "https://discover.search.hereapi.com/v1/discover"
    params = {
        "at": f"{lat},{lon}",
        "limit": 50,
        "q": "gym",  # Simple search
        "apiKey": api_key
    }
    
    try:
        print(f"\nTesting search near Lubbock ({lat}, {lon})...")
        response = requests.get(url, params=params, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            print(f"\n+ Success! Found {len(items)} gyms/fitness centers")
            
            if items:
                print("\nSample gyms found:")
                for i, place in enumerate(items[:10], 1):
                    name = place.get('title', 'Unknown')
                    address = place.get('address', {}).get('label', 'No address')
                    print(f"  {i}. {name}")
                    print(f"     {address}")
            
            print(f"\n+ HERE API is working correctly!")
            print(f"+ Total gyms found in Lubbock: {len(items)}")
            return True
            
        elif response.status_code == 401:
            print(f"\nX Error: Invalid API key (401)")
            print("Check that you copied the key correctly.")
            return False
            
        elif response.status_code == 403:
            print(f"\nX Error: Access forbidden (403)")
            print("Your API key may not have permission for Places API.")
            return False
            
        else:
            print(f"\nX Error: API returned status {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"\nX Error testing API: {e}")
        return False


if __name__ == "__main__":
    success = test_here_api()
    
    if success:
        print("\n" + "="*60)
        print("Ready to run full analysis!")
        print("="*60)
        print("\nRun: python gym_analysis.py")
    else:
        print("\n" + "="*60)
        print("Please check your HERE API key configuration.")
        print("="*60)
