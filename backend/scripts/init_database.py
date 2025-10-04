#!/usr/bin/env python3
"""
Database Initialization Script for MTG Master Suite.

This script:
1. Creates database tables
2. Creates a default user if none exists
3. Verifies database connectivity
4. Checks configuration

Usage:
    python scripts/init_database.py
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from app.core.database import init_db, get_db
from app.core.config import get_settings
from app.models.user import User
from app.models.card import Card
from app.models.deck import Deck
from app.models.collection import Collection


async def check_configuration():
    """Check and display configuration status."""
    print("🔧 Checking configuration...")
    settings = get_settings()
    
    print(f"   • App Name: {settings.app_name}")
    print(f"   • Version: {settings.app_version}")
    print(f"   • Database: {settings.database_url}")
    print(f"   • Debug Mode: {settings.debug}")
    
    # Check API keys
    print("\n🔑 API Configuration:")
    if settings.openai_api_key:
        print("   ✅ OpenAI API key configured")
    else:
        print("   ⚠️  OpenAI API key not configured")
    
    if settings.anthropic_api_key:
        print("   ✅ Anthropic API key configured")
    else:
        print("   ⚠️  Anthropic API key not configured")
    
    if not settings.openai_api_key and not settings.anthropic_api_key:
        print("   ℹ️  AI features will not be available without an API key")
    
    print(f"   • Scryfall API: {settings.scryfall_api_base}")
    
    return True


async def create_default_user():
    """Create a default user if none exists."""
    print("\n👤 Checking users...")
    
    async for db in get_db():
        try:
            result = await db.execute(select(User))
            users = result.scalars().all()
            
            if users:
                print(f"   ✅ Found {len(users)} existing user(s)")
                for user in users:
                    print(f"      • {user.username} (ID: {user.id})")
                return
            
            # Create default user
            print("   📝 Creating default user...")
            default_user = User(
                username="default",
                display_name="Default User",
                email="user@mtgmaster.local",
                preferred_format="standard",
                is_active=True,
                is_verified=True
            )
            
            db.add(default_user)
            await db.commit()
            await db.refresh(default_user)
            
            print(f"   ✅ Created default user (ID: {default_user.id})")
            print(f"      • Username: {default_user.username}")
            print(f"      • Display Name: {default_user.display_name}")
            
        except Exception as e:
            print(f"   ❌ Error creating user: {e}")
            await db.rollback()
            raise
        finally:
            break


async def check_database_content():
    """Check and display database statistics."""
    print("\n📊 Database Statistics:")
    
    async for db in get_db():
        try:
            # Count users
            user_result = await db.execute(select(User))
            user_count = len(user_result.scalars().all())
            print(f"   • Users: {user_count}")
            
            # Count cards
            card_result = await db.execute(select(Card))
            card_count = len(card_result.scalars().all())
            print(f"   • Cards: {card_count}")
            
            # Count decks
            deck_result = await db.execute(select(Deck))
            deck_count = len(deck_result.scalars().all())
            print(f"   • Decks: {deck_count}")
            
            # Count collections
            collection_result = await db.execute(select(Collection))
            collection_count = len(collection_result.scalars().all())
            print(f"   • Collections: {collection_count}")
            
            if card_count == 0:
                print("\n   ℹ️  Card database is empty. You can populate it using:")
                print("      • Scryfall API search (already integrated)")
                print("      • Bulk import endpoint: POST /api/cards/database/bulk-import")
            
        except Exception as e:
            print(f"   ❌ Error checking database: {e}")
            raise
        finally:
            break


async def main():
    """Main initialization routine."""
    print("=" * 60)
    print("MTG Master Suite - Database Initialization")
    print("=" * 60)
    
    try:
        # Check configuration
        await check_configuration()
        
        # Initialize database tables
        print("\n🗄️  Initializing database...")
        await init_db()
        print("   ✅ Database tables created/verified")
        
        # Create default user
        await create_default_user()
        
        # Check database content
        await check_database_content()
        
        print("\n" + "=" * 60)
        print("✅ Database initialization complete!")
        print("=" * 60)
        print("\n🚀 You can now start the backend server:")
        print("   python backend/main.py")
        print("\n📖 API Documentation available at:")
        print("   http://localhost:8000/docs")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print(f"❌ Initialization failed: {e}")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

