#!/usr/bin/env python3
"""
Test script for the Texas Gym Investment Analysis System
"""

import json
import os
from gym_analysis import GymAnalysisSystem


def test_config_loading():
    """Test that configuration loads correctly."""
    print("Testing configuration loading...")
    try:
        system = GymAnalysisSystem()
        assert system.config['max_towns'] == 10
        assert system.config['min_population'] == 3000
        print("+ Configuration loaded successfully")
        return True
    except Exception as e:
        print(f"X Configuration loading failed: {e}")
        return False


def test_distance_calculation():
    """Test haversine distance calculation."""
    print("Testing distance calculation...")
    try:
        system = GymAnalysisSystem()
        
        # Test distance between Houston and Dallas (approximately 240 miles)
        distance = system.haversine_distance(29.7604, -95.3698, 32.7767, -96.7970)
        expected = 240  # Approximate
        tolerance = 20  # Allow 20 mile tolerance
        
        if abs(distance - expected) < tolerance:
            print(f"+ Distance calculation correct: {distance:.1f} miles")
            return True
        else:
            print(f"X Distance calculation incorrect: {distance:.1f} miles (expected ~{expected})")
            return False
    except Exception as e:
        print(f"X Distance calculation failed: {e}")
        return False


def test_caching():
    """Test caching functionality."""
    print("Testing caching...")
    try:
        system = GymAnalysisSystem()
        
        # Test data
        test_data = {"test": "data", "number": 42}
        
        # Save to cache
        system.cache_save("test_cache.json", test_data)
        
        # Load from cache
        loaded_data = system.cache_load("test_cache.json")
        
        if loaded_data == test_data:
            print("+ Caching works correctly")
            
            # Clean up
            os.remove(system.cache_dir / "test_cache.json")
            return True
        else:
            print("X Cached data doesn't match original")
            return False
    except Exception as e:
        print(f"X Caching test failed: {e}")
        return False


def test_gym_deduplication():
    """Test gym deduplication logic."""
    print("Testing gym deduplication...")
    try:
        system = GymAnalysisSystem()
        
        # Create test gyms with duplicates
        test_gyms = [
            {
                "osm_type": "node",
                "osm_id": 123,
                "name": "Test Gym",
                "lat": 29.7604,
                "lon": -95.3698,
                "tags": {"amenity": "gym"}
            },
            {
                "osm_type": "node", 
                "osm_id": 123,  # Duplicate OSM ID
                "name": "Test Gym",
                "lat": 29.7604,
                "lon": -95.3698,
                "tags": {"amenity": "gym"}
            },
            {
                "osm_type": "node",
                "osm_id": 456,
                "name": "Another Gym",
                "lat": 29.7604,
                "lon": -95.3698,
                "tags": {"amenity": "gym"}
            }
        ]
        
        deduplicated = system.deduplicate_gyms(test_gyms)
        
        if len(deduplicated) == 2:  # Should remove one duplicate
            print("+ Deduplication works correctly")
            return True
        else:
            print(f"X Deduplication failed: expected 2, got {len(deduplicated)}")
            return False
    except Exception as e:
        print(f"X Deduplication test failed: {e}")
        return False


def test_keyword_extraction():
    """Test keyword flag extraction."""
    print("Testing keyword extraction...")
    try:
        system = GymAnalysisSystem()
        
        name = "CrossFit Houston"
        tags = {"amenity": "gym", "sport": "fitness"}
        
        keywords = system.extract_keyword_flags(name, tags)
        
        expected_keywords = ["crossfit", "fitness", "gym"]
        found_keywords = keywords.split(",")
        
        if all(keyword in found_keywords for keyword in expected_keywords):
            print("+ Keyword extraction works correctly")
            return True
        else:
            print(f"X Keyword extraction failed: got '{keywords}'")
            return False
    except Exception as e:
        print(f"X Keyword extraction test failed: {e}")
        return False


def run_all_tests():
    """Run all tests."""
    print("Texas Gym Analysis System - Test Suite")
    print("=" * 50)
    
    tests = [
        test_config_loading,
        test_distance_calculation,
        test_caching,
        test_gym_deduplication,
        test_keyword_extraction
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("+ All tests passed! System is ready to use.")
    else:
        print("X Some tests failed. Please check the issues above.")
    
    return passed == total


if __name__ == "__main__":
    run_all_tests()
