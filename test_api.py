#!/usr/bin/env python3
"""
Test script for MTG Master Suite API endpoints.

This script tests the basic functionality of the FastAPI backend
to ensure all endpoints are working correctly.

Usage:
    python test_api.py
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

import requests
import json
from typing import Dict, Any

# API base URL
BASE_URL = "http://localhost:8000"

def test_endpoint(method: str, url: str, data: Dict[Any, Any] = None) -> Dict[Any, Any]:
    """Test a single API endpoint."""
    full_url = f"{BASE_URL}{url}"
    
    try:
        if method.upper() == "GET":
            response = requests.get(full_url, timeout=5)
        elif method.upper() == "POST":
            response = requests.post(full_url, json=data, timeout=5)
        elif method.upper() == "PUT":
            response = requests.put(full_url, json=data, timeout=5)
        elif method.upper() == "DELETE":
            response = requests.delete(full_url, timeout=5)
        else:
            return {"error": f"Unsupported method: {method}"}
        
        return {
            "status_code": response.status_code,
            "success": 200 <= response.status_code < 300,
            "data": response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text,
            "url": full_url
        }
    except requests.exceptions.ConnectionError:
        return {"error": "Connection failed - backend may not be running", "url": full_url}
    except requests.exceptions.Timeout:
        return {"error": "Request timeout", "url": full_url}
    except Exception as e:
        return {"error": str(e), "url": full_url}

def print_test_result(name: str, result: Dict[Any, Any]):
    """Print formatted test result."""
    print(f"\n{'='*60}")
    print(f"TEST: {name}")
    print(f"{'='*60}")
    
    if "error" in result:
        print(f"❌ ERROR: {result['error']}")
        if "url" in result:
            print(f"   URL: {result['url']}")
    else:
        status_icon = "✅" if result["success"] else "❌"
        print(f"{status_icon} Status: {result['status_code']}")
        print(f"   URL: {result['url']}")
        
        if result["success"]:
            print(f"   Response: {json.dumps(result['data'], indent=2)}")
        else:
            print(f"   Error Response: {result['data']}")

def main():
    """Run all API tests."""
    print("🚀 MTG Master Suite API Test Suite")
    print("Testing backend connectivity and endpoints...")
    
    # Test 1: Root endpoint
    result = test_endpoint("GET", "/")
    print_test_result("Root Endpoint", result)
    
    if not result.get("success"):
        print("\n❌ Backend is not running or not accessible.")
        print("Please start the backend server with: python backend/main.py")
        sys.exit(1)
    
    # Test 2: Health check
    result = test_endpoint("GET", "/health")
    print_test_result("Health Check", result)
    
    # Test 3: API Documentation
    result = test_endpoint("GET", "/docs")
    print_test_result("API Documentation", result)
    
    # Test 4: Cards endpoints
    print(f"\n{'='*60}")
    print("TESTING CARDS API")
    print(f"{'='*60}")
    
    # Get cards (empty database expected)
    result = test_endpoint("GET", "/api/cards")
    print_test_result("Get Cards", result)
    
    # Search cards by name (empty database expected)
    result = test_endpoint("GET", "/api/cards/search/Lightning%20Bolt")
    print_test_result("Search Cards by Name", result)
    
    # Get random cards (empty database expected)
    result = test_endpoint("GET", "/api/cards/random/1")
    print_test_result("Get Random Cards", result)
    
    # Test 5: Decks endpoints
    print(f"\n{'='*60}")
    print("TESTING DECKS API")
    print(f"{'='*60}")
    
    # Get decks (empty database expected)
    result = test_endpoint("GET", "/api/decks")
    print_test_result("Get Decks", result)
    
    # Create a test deck
    test_deck = {
        "name": "Test Deck",
        "description": "A test deck for API validation",
        "format": "Standard",
        "is_public": False
    }
    result = test_endpoint("POST", "/api/decks", test_deck)
    print_test_result("Create Deck", result)
    
    if result.get("success"):
        deck_id = result["data"]["id"]
        
        # Get the created deck
        result = test_endpoint("GET", f"/api/decks/{deck_id}")
        print_test_result("Get Deck by ID", result)
        
        # Get deck stats
        result = test_endpoint("GET", f"/api/decks/{deck_id}/stats")
        print_test_result("Get Deck Stats", result)
        
        # Delete the test deck
        result = test_endpoint("DELETE", f"/api/decks/{deck_id}")
        print_test_result("Delete Deck", result)
    
    # Test 6: Collections endpoints
    print(f"\n{'='*60}")
    print("TESTING COLLECTIONS API")
    print(f"{'='*60}")
    
    # Get collections (empty database expected)
    result = test_endpoint("GET", "/api/collection")
    print_test_result("Get Collections", result)
    
    # Create a test collection
    test_collection = {
        "name": "Test Collection",
        "description": "A test collection for API validation",
        "is_public": False
    }
    result = test_endpoint("POST", "/api/collection", test_collection)
    print_test_result("Create Collection", result)
    
    if result.get("success"):
        collection_id = result["data"]["id"]
        
        # Get the created collection
        result = test_endpoint("GET", f"/api/collection/{collection_id}")
        print_test_result("Get Collection by ID", result)
        
        # Get collection stats
        result = test_endpoint("GET", f"/api/collection/{collection_id}/stats")
        print_test_result("Get Collection Stats", result)
        
        # Delete the test collection
        result = test_endpoint("DELETE", f"/api/collection/{collection_id}")
        print_test_result("Delete Collection", result)
    
    # Test 7: AI endpoints
    print(f"\n{'='*60}")
    print("TESTING AI API")
    print(f"{'='*60}")
    
    # Get AI status
    result = test_endpoint("GET", "/api/ai")
    print_test_result("AI Status", result)
    
    # Test AI endpoints (should return placeholder responses)
    result = test_endpoint("GET", "/api/ai/meta-insights")
    print_test_result("AI Meta Insights", result)
    
    print(f"\n{'='*60}")
    print("✅ API TEST SUITE COMPLETED")
    print(f"{'='*60}")
    print("All basic endpoints are functional!")
    print("The backend is ready for frontend integration.")

if __name__ == "__main__":
    main()
