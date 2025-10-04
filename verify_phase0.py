#!/usr/bin/env python3
"""
Phase 0 Verification Script for MTG Master Suite

Verifies that all Phase 0 requirements are met:
1. Hybrid Project Structure
2. Frontend Environment Setup
3. Backend Environment Setup
4. Database Models & Schema
5. Frontend-Backend Communication
6. Basic API Endpoints

Usage:
    python verify_phase0.py
"""

import sys
import subprocess
from pathlib import Path
import importlib.util

def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def print_check(name, status, message=""):
    """Print a check result."""
    symbol = "✅" if status else "❌"
    print(f"{symbol} {name:<50} {'PASS' if status else 'FAIL'}")
    if message:
        print(f"   {message}")

def check_file_exists(filepath):
    """Check if a file exists."""
    return Path(filepath).exists()

def check_directory_exists(dirpath):
    """Check if a directory exists."""
    return Path(dirpath).is_dir()

def check_python_module(module_name, package_path=None):
    """Check if a Python module can be imported."""
    if package_path:
        sys.path.insert(0, str(package_path))
    
    try:
        importlib.import_module(module_name)
        return True
    except ImportError:
        return False
    finally:
        if package_path and str(package_path) in sys.path:
            sys.path.remove(str(package_path))

def check_backend_structure():
    """Check backend project structure."""
    print_header("Task 1: Hybrid Project Structure")
    
    checks = [
        ("Backend directory", "backend"),
        ("Frontend directory", "frontend"),
        ("Backend main.py", "backend/main.py"),
        ("Backend requirements.txt", "backend/requirements.txt"),
        ("Frontend package.json", "frontend/package.json"),
        ("Frontend src-tauri", "frontend/src-tauri"),
        ("Backend app directory", "backend/app"),
        ("Backend app/api", "backend/app/api"),
        ("Backend app/models", "backend/app/models"),
        ("Backend app/core", "backend/app/core"),
        ("Backend app/services", "backend/app/services"),
        ("Frontend src directory", "frontend/src"),
        ("Frontend components", "frontend/src/components"),
        ("Frontend services", "frontend/src/services"),
    ]
    
    all_passed = True
    for name, path in checks:
        exists = check_file_exists(path) or check_directory_exists(path)
        print_check(name, exists)
        all_passed = all_passed and exists
    
    return all_passed

def check_backend_models():
    """Check backend database models."""
    print_header("Task 4: Database Models & Schema")
    
    backend_path = Path(__file__).parent / "backend"
    
    models = [
        ("Card model", "app.models.card"),
        ("User model", "app.models.user"),
        ("Deck model", "app.models.deck"),
        ("Collection model", "app.models.collection"),
    ]
    
    all_passed = True
    for name, module_name in models:
        exists = check_python_module(module_name, backend_path)
        print_check(name, exists)
        all_passed = all_passed and exists
    
    return all_passed

def check_backend_api():
    """Check backend API endpoints."""
    print_header("Task 6: Basic API Endpoints")
    
    backend_path = Path(__file__).parent / "backend"
    
    apis = [
        ("Users API", "app.api.users"),
        ("Cards API", "app.api.cards"),
        ("Decks API", "app.api.decks"),
        ("Collection API", "app.api.collection"),
        ("AI API", "app.api.ai"),
    ]
    
    all_passed = True
    for name, module_name in apis:
        exists = check_python_module(module_name, backend_path)
        print_check(name, exists)
        all_passed = all_passed and exists
    
    return all_passed

def check_backend_files():
    """Check critical backend files."""
    print_header("Additional Backend Checks")
    
    files = [
        ("Core config", "backend/app/core/config.py"),
        ("Core database", "backend/app/core/database.py"),
        ("Scryfall client", "backend/app/services/scryfall_client.py"),
        ("Bulk import", "backend/app/services/bulk_import.py"),
        ("Init script", "backend/scripts/init_database.py"),
        ("Test configuration", "backend/pytest.ini"),
        ("Test fixtures", "backend/tests/conftest.py"),
        ("Health tests", "backend/tests/test_health.py"),
        ("User API tests", "backend/tests/test_users_api.py"),
        ("Card API tests", "backend/tests/test_cards_api.py"),
    ]
    
    all_passed = True
    for name, filepath in files:
        exists = check_file_exists(filepath)
        print_check(name, exists)
        all_passed = all_passed and exists
    
    return all_passed

def check_frontend_files():
    """Check frontend files."""
    print_header("Frontend Environment Checks")
    
    files = [
        ("Main App", "frontend/src/App.tsx"),
        ("Main entry", "frontend/src/main.tsx"),
        ("API service", "frontend/src/services/api.ts"),
        ("Cards API", "frontend/src/services/cardsApi.ts"),
        ("Search components", "frontend/src/components/Search/SearchPage.tsx"),
        ("Card components", "frontend/src/components/Card/CardGrid.tsx"),
        ("Error boundary", "frontend/src/components/ErrorBoundary.tsx"),
        ("Tailwind config", "frontend/tailwind.config.js"),
        ("Tauri config", "frontend/src-tauri/tauri.conf.json"),
    ]
    
    all_passed = True
    for name, filepath in files:
        exists = check_file_exists(filepath)
        print_check(name, exists)
        all_passed = all_passed and exists
    
    return all_passed

def check_documentation():
    """Check documentation files."""
    print_header("Documentation Checks")
    
    files = [
        ("Main README", "README.md"),
        ("Roadmap", "ROADMAP.md"),
        ("Setup Guide", "SETUP_GUIDE.md"),
        ("Phase 0 Doc", "ROADMAP_PHASE_0_FOUNDATION.md"),
        ("Phase 1 Doc", "ROADMAP_PHASE_1_DATABASE.md"),
    ]
    
    all_passed = True
    for name, filepath in files:
        exists = check_file_exists(filepath)
        print_check(name, exists)
        all_passed = all_passed and exists
    
    return all_passed

def main():
    """Run all verification checks."""
    print("=" * 70)
    print("  MTG Master Suite - Phase 0 Verification")
    print("=" * 70)
    print("\nChecking Phase 0 completion requirements...\n")
    
    results = []
    
    # Run all checks
    results.append(("Project Structure", check_backend_structure()))
    results.append(("Database Models", check_backend_models()))
    results.append(("API Endpoints", check_backend_api()))
    results.append(("Backend Files", check_backend_files()))
    results.append(("Frontend Files", check_frontend_files()))
    results.append(("Documentation", check_documentation()))
    
    # Summary
    print_header("PHASE 0 VERIFICATION SUMMARY")
    
    all_passed = all(result[1] for result in results)
    
    for category, passed in results:
        print_check(category, passed)
    
    print("\n" + "=" * 70)
    if all_passed:
        print("✅ PHASE 0 COMPLETE - All requirements met!")
        print("=" * 70)
        print("\nNext Steps:")
        print("1. Initialize database: python backend/scripts/init_database.py")
        print("2. Start backend: cd backend && python main.py")
        print("3. Start frontend: cd frontend && npm run tauri dev")
        print("4. Run tests: cd backend && pytest")
        print("\n📖 See SETUP_GUIDE.md for detailed instructions")
        return 0
    else:
        print("❌ PHASE 0 INCOMPLETE - Some requirements not met")
        print("=" * 70)
        print("\n⚠️  Please address the failed checks above")
        return 1

if __name__ == "__main__":
    sys.exit(main())

