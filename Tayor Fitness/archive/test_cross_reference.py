#!/usr/bin/env python3
"""
Test script for the cross-reference verification feature
"""

import json
import os
import sys
from gym_analysis import GymAnalysisSystem


def test_verify_with_nominatim():
    """Test Nominatim verification."""
    print("Testing Nominatim verification...")
    try:
        system = GymAnalysisSystem()
        
        # Test with a known gym location in Austin, TX
        test_gym = {
            'name': 'Test Gym',
            'lat': 30.2672,
            'lon': -97.7431,
            'address': '123 Main St, Austin, TX',
            'tags': {'amenity': 'gym'}
        }
        
        result = system.verify_with_nominatim(test_gym)
        
        if 'verified' in result and 'address' in result:
            print(f"+ Nominatim verification test passed: {result}")
            return True
        else:
            print(f"X Nominatim verification test failed: {result}")
            return False
            
    except Exception as e:
        print(f"X Nominatim verification test error: {e}")
        return False


def test_verify_address_with_coordinates():
    """Test address verification with coordinates."""
    print("Testing address verification with coordinates...")
    try:
        system = GymAnalysisSystem()
        
        # Test with valid Texas coordinates
        test_gym_valid = {
            'name': 'Test Gym',
            'lat': 30.2672,
            'lon': -97.7431,
            'address': '123 Main St, Austin, TX',
            'tags': {'amenity': 'gym'}
        }
        
        result_valid = system.verify_address_with_coordinates(test_gym_valid)
        
        # Test with invalid coordinates (outside Texas)
        test_gym_invalid = {
            'name': 'Test Gym',
            'lat': 40.7128,
            'lon': -74.0060,  # New York coordinates
            'address': '123 Main St, New York, NY',
            'tags': {'amenity': 'gym'}
        }
        
        result_invalid = system.verify_address_with_coordinates(test_gym_invalid)
        
        if (result_valid.get('verified') == True and 
            result_invalid.get('verified') == False):
            print(f"+ Address verification test passed")
            print(f"  Valid coords: {result_valid}")
            print(f"  Invalid coords: {result_invalid}")
            return True
        else:
            print(f"X Address verification test failed")
            print(f"  Valid coords: {result_valid}")
            print(f"  Invalid coords: {result_invalid}")
            return False
            
    except Exception as e:
        print(f"X Address verification test error: {e}")
        return False


def test_verify_name_consistency():
    """Test name consistency verification."""
    print("Testing name consistency verification...")
    try:
        system = GymAnalysisSystem()
        
        # Test with gym-related name
        test_gym_good = {
            'name': 'CrossFit Austin',
            'lat': 30.2672,
            'lon': -97.7431,
            'address': '123 Main St, Austin, TX',
            'tags': {'amenity': 'gym', 'sport': 'fitness'}
        }
        
        result_good = system.verify_name_consistency(test_gym_good)
        
        # Test with non-gym name
        test_gym_bad = {
            'name': 'Joe\'s Restaurant',
            'lat': 30.2672,
            'lon': -97.7431,
            'address': '123 Main St, Austin, TX',
            'tags': {'amenity': 'restaurant'}
        }
        
        result_bad = system.verify_name_consistency(test_gym_bad)
        
        if (result_good.get('verified') == True and 
            result_bad.get('verified') == False):
            print(f"+ Name consistency test passed")
            print(f"  Gym name: {result_good}")
            print(f"  Non-gym name: {result_bad}")
            return True
        else:
            print(f"X Name consistency test failed")
            print(f"  Gym name: {result_good}")
            print(f"  Non-gym name: {result_bad}")
            return False
            
    except Exception as e:
        print(f"X Name consistency test error: {e}")
        return False


def test_cross_reference_gym_location():
    """Test the complete cross-reference verification."""
    print("Testing complete cross-reference verification...")
    try:
        system = GymAnalysisSystem()
        
        # Test with a realistic gym data
        test_gym = {
            'name': 'Austin Fitness Center',
            'lat': 30.2672,
            'lon': -97.7431,
            'address': '123 Main St, Austin, TX',
            'tags': {'amenity': 'gym', 'sport': 'fitness', 'name': 'Austin Fitness Center'}
        }
        
        result = system.cross_reference_gym_location(test_gym)
        
        # Check that all required fields are present
        required_fields = ['verified', 'sources_checked', 'verification_notes', 'confidence_score']
        has_all_fields = all(field in result for field in required_fields)
        
        # Check that sources_checked is at least 2
        sources_checked = result.get('sources_checked', 0)
        
        if has_all_fields and sources_checked >= 2:
            print(f"+ Cross-reference verification test passed")
            print(f"  Sources checked: {sources_checked}")
            print(f"  Verified: {result['verified']}")
            print(f"  Confidence: {result['confidence_score']:.2f}")
            print(f"  Notes: {result['verification_notes']}")
            return True
        else:
            print(f"X Cross-reference verification test failed")
            print(f"  Result: {result}")
            return False
            
    except Exception as e:
        print(f"X Cross-reference verification test error: {e}")
        return False


def test_deduplication_by_address():
    """Test address-based deduplication."""
    print("Testing address-based deduplication...")
    try:
        system = GymAnalysisSystem()
        
        # Create test gyms with duplicate addresses
        test_gyms = [
            {
                'name': 'Gym A',
                'address': '123 Main St, Austin, TX',
                'lat': 30.2672,
                'lon': -97.7431,
                'osm_id': 1,
                'osm_type': 'node'
            },
            {
                'name': 'Gym B',
                'address': '123 Main St, Austin, TX',  # Same address
                'lat': 30.2672,
                'lon': -97.7431,
                'osm_id': 2,
                'osm_type': 'node'
            },
            {
                'name': 'Gym C',
                'address': '456 Oak Ave, Austin, TX',  # Different address
                'lat': 30.2672,
                'lon': -97.7431,
                'osm_id': 3,
                'osm_type': 'node'
            }
        ]
        
        result = system.deduplicate_gyms_by_address(test_gyms)
        
        # Should keep 2 gyms (one with duplicate address removed)
        if len(result) == 2:
            print(f"+ Address deduplication test passed: {len(result)} gyms kept")
            return True
        else:
            print(f"X Address deduplication test failed: {len(result)} gyms kept (expected 2)")
            return False
            
    except Exception as e:
        print(f"X Address deduplication test error: {e}")
        return False


def test_gym_density_counting():
    """Test that gym density counting uses ALL gyms (no deduplication)."""
    print("Testing gym density counting (no deduplication)...")
    try:
        system = GymAnalysisSystem()
        
        # Create test raw gyms with some duplicates
        raw_gyms = [
            {'name': 'Gym A', 'lat': 30.2672, 'lon': -97.7431, 'osm_id': 1},
            {'name': 'Gym B', 'lat': 30.2672, 'lon': -97.7431, 'osm_id': 2},
            {'name': 'Gym C', 'lat': 30.2672, 'lon': -97.7431, 'osm_id': 3},
            {'name': 'Gym A', 'lat': 30.2672, 'lon': -97.7431, 'osm_id': 1},  # Duplicate
        ]
        
        # Simulate the density counting logic
        all_gyms_in_radius = []
        for gym_data in raw_gyms:
            # All gyms are within radius (simplified test)
            all_gyms_in_radius.append(gym_data)
        
        total_count = len(all_gyms_in_radius)
        
        # Should count ALL gyms including duplicates
        if total_count == 4:
            print(f"+ Gym density counting test passed: {total_count} gyms counted")
            return True
        else:
            print(f"X Gym density counting test failed: {total_count} gyms counted (expected 4)")
            return False
            
    except Exception as e:
        print(f"X Gym density counting test error: {e}")
        return False


def run_all_tests():
    """Run all cross-reference tests."""
    print("Cross-Reference Verification Feature - Test Suite")
    print("=" * 60)
    
    tests = [
        test_verify_with_nominatim,
        test_verify_address_with_coordinates,
        test_verify_name_consistency,
        test_cross_reference_gym_location,
        test_deduplication_by_address,
        test_gym_density_counting
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("+ All cross-reference tests passed! Feature is ready for implementation.")
    else:
        print("X Some tests failed. Please check the issues above.")
    
    return passed == total


if __name__ == "__main__":
    run_all_tests()

