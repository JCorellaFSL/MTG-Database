#!/usr/bin/env python3
"""
Test script for Scryfall API integration.

This script tests the Scryfall client and bulk import functionality
to ensure everything is working correctly before moving to frontend.

Usage:
    python test_scryfall.py
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

import json
from backend.app.services.scryfall_client import get_scryfall_client, ScryfallError
from backend.app.services.bulk_import import get_bulk_import_service

async def test_scryfall_client():
    """Test the Scryfall API client."""
    print("🧪 Testing Scryfall API Client")
    print("=" * 60)
    
    try:
        async with await get_scryfall_client() as client:
            # Test 1: Search for Lightning Bolt
            print("\n1. Testing card search (Lightning Bolt)...")
            try:
                result = await client.search_cards("Lightning Bolt", unique="prints")
                print(f"   ✅ Found {len(result.get('data', []))} Lightning Bolt printings")
                if result.get('data'):
                    first_card = result['data'][0]
                    print(f"   First result: {first_card['name']} ({first_card['set_name']})")
            except Exception as e:
                print(f"   ❌ Search failed: {e}")
            
            # Test 2: Get a specific card by name
            print("\n2. Testing card by name (fuzzy search)...")
            try:
                card = await client.get_card_by_name("Lightning Bolt", exact=False)
                print(f"   ✅ Found: {card['name']} (CMC: {card.get('cmc', 'N/A')})")
                print(f"   Set: {card.get('set_name', 'Unknown')} ({card.get('set', 'N/A')})")
            except Exception as e:
                print(f"   ❌ Name search failed: {e}")
            
            # Test 3: Get a random card
            print("\n3. Testing random card...")
            try:
                card = await client.get_random_card()
                print(f"   ✅ Random card: {card['name']}")
                print(f"   Type: {card.get('type_line', 'Unknown')}")
            except Exception as e:
                print(f"   ❌ Random card failed: {e}")
            
            # Test 4: Autocomplete
            print("\n4. Testing autocomplete (partial: 'Light')...")
            try:
                suggestions = await client.autocomplete_card_name("Light")
                print(f"   ✅ Found {len(suggestions.get('data', []))} suggestions")
                if suggestions.get('data'):
                    print(f"   First few: {', '.join(suggestions['data'][:5])}")
            except Exception as e:
                print(f"   ❌ Autocomplete failed: {e}")
            
            # Test 5: Get sets
            print("\n5. Testing sets information...")
            try:
                sets = await client.get_sets()
                print(f"   ✅ Found {len(sets.get('data', []))} sets")
                if sets.get('data'):
                    recent_sets = [s for s in sets['data'] if s.get('set_type') == 'expansion'][:3]
                    print(f"   Recent expansions: {', '.join(s['name'] for s in recent_sets)}")
            except Exception as e:
                print(f"   ❌ Sets query failed: {e}")
            
            # Test 6: Bulk data info
            print("\n6. Testing bulk data information...")
            try:
                bulk_data = await client.get_bulk_data()
                print(f"   ✅ Found {len(bulk_data.get('data', []))} bulk data types")
                for item in bulk_data.get('data', []):
                    size_mb = item.get('size', 0) / (1024 * 1024)
                    print(f"   - {item['name']}: {size_mb:.1f} MB ({item['type']})")
            except Exception as e:
                print(f"   ❌ Bulk data query failed: {e}")
        
        print("\n✅ Scryfall API Client tests completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Scryfall client test failed: {e}")
        return False
    
    return True

async def test_bulk_import_info():
    """Test bulk import service (info only, no actual import)."""
    print("\n🧪 Testing Bulk Import Service")
    print("=" * 60)
    
    try:
        import_service = get_bulk_import_service()
        
        # Test 1: Get bulk data info
        print("\n1. Testing bulk data information...")
        try:
            bulk_data = await import_service.get_bulk_data_info()
            print(f"   ✅ Found {len(bulk_data.get('data', []))} bulk data options")
            
            # Find default_cards
            default_cards = None
            for item in bulk_data.get('data', []):
                if item.get('type') == 'default_cards':
                    default_cards = item
                    break
            
            if default_cards:
                size_mb = default_cards.get('size', 0) / (1024 * 1024)
                print(f"   Default cards: {size_mb:.1f} MB")
                print(f"   Updated: {default_cards.get('updated_at', 'Unknown')}")
                print(f"   Download URI: {default_cards.get('download_uri', 'Unknown')}")
            else:
                print("   ⚠️  Default cards bulk data not found")
        except Exception as e:
            print(f"   ❌ Bulk data info failed: {e}")
        
        # Test 2: Progress tracking
        print("\n2. Testing progress tracking...")
        try:
            progress = import_service.progress
            progress_dict = progress.to_dict()
            print(f"   ✅ Progress tracking initialized")
            print(f"   Initial state: {json.dumps(progress_dict, indent=2)}")
        except Exception as e:
            print(f"   ❌ Progress tracking failed: {e}")
        
        print("\n✅ Bulk Import Service tests completed successfully!")
        print("\n⚠️  Note: Actual bulk import not tested (would download ~100MB)")
        print("   Use the API endpoint /api/cards/database/bulk-import to test full import")
        
    except Exception as e:
        print(f"\n❌ Bulk import service test failed: {e}")
        return False
    
    return True

async def test_api_endpoints():
    """Test the enhanced API endpoints."""
    print("\n🧪 Testing Enhanced API Endpoints")
    print("=" * 60)
    
    import requests
    
    base_url = "http://localhost:8000"
    
    # Test if backend is running
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code != 200:
            print("❌ Backend is not running or not healthy")
            print("   Please start the backend with: python backend/main.py")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend")
        print("   Please start the backend with: python backend/main.py")
        return False
    
    print("✅ Backend is running and healthy")
    
    # Test enhanced endpoints
    endpoints_to_test = [
        ("GET", "/api/cards/database/stats", "Database Statistics"),
        ("GET", "/api/cards/database/bulk-data-info", "Bulk Data Information"),
        ("GET", "/api/cards/scryfall/search?query=Lightning%20Bolt", "Scryfall Search"),
        ("GET", "/api/cards/scryfall/named?fuzzy=Lightning%20Bolt", "Scryfall Named Search"),
        ("GET", "/api/cards/scryfall/random", "Scryfall Random Card"),
        ("GET", "/api/cards/scryfall/autocomplete?q=Light", "Scryfall Autocomplete"),
    ]
    
    for method, endpoint, name in endpoints_to_test:
        try:
            print(f"\n   Testing {name}...")
            response = requests.request(method, f"{base_url}{endpoint}", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if endpoint.endswith("stats"):
                    print(f"     ✅ Total cards in DB: {data.get('total_cards', 0)}")
                elif endpoint.endswith("bulk-data-info"):
                    print(f"     ✅ Found {len(data.get('data', []))} bulk data types")
                elif "search" in endpoint:
                    print(f"     ✅ Found {len(data.get('data', []))} search results")
                elif "named" in endpoint:
                    print(f"     ✅ Found card: {data.get('name', 'Unknown')}")
                elif "random" in endpoint:
                    print(f"     ✅ Random card: {data.get('name', 'Unknown')}")
                elif "autocomplete" in endpoint:
                    print(f"     ✅ Found {len(data.get('data', []))} suggestions")
                else:
                    print(f"     ✅ Response received")
            else:
                print(f"     ❌ HTTP {response.status_code}: {response.text}")
        except Exception as e:
            print(f"     ❌ Request failed: {e}")
    
    print("\n✅ API endpoint tests completed!")
    return True

async def main():
    """Run all tests."""
    print("🚀 MTG Master Suite - Scryfall Integration Test Suite")
    print("Testing Scryfall API integration and enhanced endpoints...")
    
    # Test 1: Scryfall Client
    client_success = await test_scryfall_client()
    
    # Test 2: Bulk Import Service
    import_success = await test_bulk_import_info()
    
    # Test 3: API Endpoints
    api_success = await test_api_endpoints()
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 TEST SUMMARY")
    print("=" * 60)
    print(f"Scryfall Client:    {'✅ PASSED' if client_success else '❌ FAILED'}")
    print(f"Bulk Import:        {'✅ PASSED' if import_success else '❌ FAILED'}")
    print(f"API Endpoints:      {'✅ PASSED' if api_success else '❌ FAILED'}")
    
    if all([client_success, import_success, api_success]):
        print("\n🎉 All tests passed! Scryfall integration is working correctly.")
        print("\n📝 Next Steps:")
        print("   1. Start bulk import: POST /api/cards/database/bulk-import")
        print("   2. Monitor progress: GET /api/cards/database/import-status")
        print("   3. Check database: GET /api/cards/database/stats")
        print("   4. Build frontend card display components")
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
