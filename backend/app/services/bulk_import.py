"""
Bulk Data Import Service for MTG Master Suite.

Handles downloading and importing Scryfall bulk data into the local database.
Provides progress tracking, error handling, and incremental updates.
"""

import asyncio
import json
import gzip
from typing import Dict, List, Optional, Any, AsyncGenerator, Callable
from datetime import datetime, timezone
import logging
from pathlib import Path
import tempfile
import aiofiles
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func

from ..core.database import get_db
from ..models.card import Card
from .scryfall_client import get_scryfall_client, ScryfallError

# Configure logging
logger = logging.getLogger(__name__)

class BulkImportError(Exception):
    """Base exception for bulk import errors."""
    pass

class BulkImportProgress:
    """Track progress of bulk import operations."""
    
    def __init__(self):
        self.total_cards = 0
        self.processed_cards = 0
        self.imported_cards = 0
        self.updated_cards = 0
        self.skipped_cards = 0
        self.error_cards = 0
        self.start_time = datetime.now(timezone.utc)
        self.current_operation = "Starting..."
        self.errors: List[str] = []
    
    @property
    def progress_percentage(self) -> float:
        """Get progress as percentage."""
        if self.total_cards == 0:
            return 0.0
        return (self.processed_cards / self.total_cards) * 100
    
    @property
    def elapsed_time(self) -> float:
        """Get elapsed time in seconds."""
        return (datetime.now(timezone.utc) - self.start_time).total_seconds()
    
    @property
    def cards_per_second(self) -> float:
        """Get processing rate."""
        if self.elapsed_time == 0:
            return 0.0
        return self.processed_cards / self.elapsed_time
    
    @property
    def estimated_time_remaining(self) -> float:
        """Estimate remaining time in seconds."""
        if self.cards_per_second == 0 or self.processed_cards == 0:
            return 0.0
        remaining_cards = self.total_cards - self.processed_cards
        return remaining_cards / self.cards_per_second
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert progress to dictionary."""
        return {
            "total_cards": self.total_cards,
            "processed_cards": self.processed_cards,
            "imported_cards": self.imported_cards,
            "updated_cards": self.updated_cards,
            "skipped_cards": self.skipped_cards,
            "error_cards": self.error_cards,
            "progress_percentage": self.progress_percentage,
            "elapsed_time": self.elapsed_time,
            "cards_per_second": self.cards_per_second,
            "estimated_time_remaining": self.estimated_time_remaining,
            "current_operation": self.current_operation,
            "errors": self.errors[-10:]  # Last 10 errors only
        }

class BulkImportService:
    """Service for importing Scryfall bulk data."""
    
    def __init__(self):
        self.progress = BulkImportProgress()
        self._progress_callbacks: List[Callable[[BulkImportProgress], None]] = []
    
    def add_progress_callback(self, callback: Callable[[BulkImportProgress], None]):
        """Add a callback to receive progress updates."""
        self._progress_callbacks.append(callback)
    
    def _notify_progress(self):
        """Notify all progress callbacks."""
        for callback in self._progress_callbacks:
            try:
                callback(self.progress)
            except Exception as e:
                logger.warning(f"Progress callback error: {e}")
    
    async def get_bulk_data_info(self) -> Dict[str, Any]:
        """Get information about available bulk data downloads."""
        try:
            async with await get_scryfall_client() as client:
                bulk_data = await client.get_bulk_data()
                return bulk_data
        except ScryfallError as e:
            raise BulkImportError(f"Failed to get bulk data info: {e}")
    
    async def download_bulk_data(
        self, 
        bulk_type: str = "default_cards",
        download_path: Optional[Path] = None
    ) -> Path:
        """
        Download bulk data file.
        
        Args:
            bulk_type: Type of bulk data to download
            download_path: Optional path to save file
        
        Returns:
            Path to downloaded file
        """
        self.progress.current_operation = "Getting bulk data information..."
        self._notify_progress()
        
        try:
            # Get bulk data information
            bulk_data = await self.get_bulk_data_info()
            
            # Find the requested bulk data type
            bulk_item = None
            for item in bulk_data.get("data", []):
                if item.get("type") == bulk_type:
                    bulk_item = item
                    break
            
            if not bulk_item:
                raise BulkImportError(f"Bulk data type '{bulk_type}' not found")
            
            # Prepare download path
            if download_path is None:
                download_path = Path(tempfile.gettempdir()) / f"scryfall_{bulk_type}.json"
            
            self.progress.current_operation = f"Downloading {bulk_item['name']}..."
            self._notify_progress()
            
            logger.info(f"Downloading bulk data: {bulk_item['name']}")
            logger.info(f"File size: {bulk_item.get('size', 'unknown')} bytes")
            logger.info(f"Updated: {bulk_item.get('updated_at', 'unknown')}")
            
            # Download the file
            async with await get_scryfall_client() as client:
                total_size = bulk_item.get("size", 0)
                downloaded_size = 0
                
                async with aiofiles.open(download_path, "wb") as f:
                    async for chunk in client.download_bulk_data(bulk_item):
                        await f.write(chunk)
                        downloaded_size += len(chunk)
                        
                        # Update progress
                        if total_size > 0:
                            progress = (downloaded_size / total_size) * 100
                            self.progress.current_operation = f"Downloading... {progress:.1f}%"
                            self._notify_progress()
            
            logger.info(f"Downloaded bulk data to: {download_path}")
            return download_path
            
        except Exception as e:
            error_msg = f"Failed to download bulk data: {e}"
            logger.error(error_msg)
            raise BulkImportError(error_msg)
    
    async def parse_bulk_data_file(self, file_path: Path) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Parse bulk data file and yield card data.
        
        Args:
            file_path: Path to bulk data file
        
        Yields:
            Card data dictionaries
        """
        self.progress.current_operation = "Reading bulk data file..."
        self._notify_progress()
        
        try:
            # Determine if file is gzipped
            is_gzipped = file_path.suffix == '.gz'
            
            if is_gzipped:
                # Handle gzipped file
                import gzip
                with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                    content = f.read()
            else:
                # Handle regular file
                async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                    content = await f.read()
            
            # Parse JSON
            try:
                cards_data = json.loads(content)
            except json.JSONDecodeError as e:
                raise BulkImportError(f"Invalid JSON in bulk data file: {e}")
            
            if not isinstance(cards_data, list):
                raise BulkImportError("Bulk data file does not contain a list of cards")
            
            self.progress.total_cards = len(cards_data)
            logger.info(f"Found {self.progress.total_cards} cards in bulk data file")
            
            # Yield each card
            for card_data in cards_data:
                yield card_data
                
        except Exception as e:
            error_msg = f"Failed to parse bulk data file: {e}"
            logger.error(error_msg)
            raise BulkImportError(error_msg)
    
    def _convert_scryfall_card_to_model(self, card_data: Dict[str, Any]) -> Optional[Card]:
        """
        Convert Scryfall card data to Card model.
        
        Args:
            card_data: Raw card data from Scryfall
        
        Returns:
            Card model instance or None if conversion fails
        """
        try:
            # Extract basic information
            card = Card(
                id=card_data["id"],
                oracle_id=card_data.get("oracle_id"),
                multiverse_ids=card_data.get("multiverse_ids", []),
                mtgo_id=card_data.get("mtgo_id"),
                mtgo_foil_id=card_data.get("mtgo_foil_id"),
                arena_id=card_data.get("arena_id"),
                tcgplayer_id=card_data.get("tcgplayer_id"),
                name=card_data["name"],
                lang=card_data.get("lang", "en"),
                released_at=datetime.fromisoformat(card_data["released_at"]).date() if card_data.get("released_at") else None,
                uri=card_data.get("uri"),
                scryfall_uri=card_data.get("scryfall_uri"),
                layout=card_data.get("layout"),
                highres_image=card_data.get("highres_image", False),
                image_status=card_data.get("image_status"),
                mana_cost=card_data.get("mana_cost"),
                cmc=card_data.get("cmc"),
                type_line=card_data.get("type_line", ""),
                oracle_text=card_data.get("oracle_text"),
                power=card_data.get("power"),
                toughness=card_data.get("toughness"),
                colors=card_data.get("colors", []),
                color_identity=card_data.get("color_identity", []),
                keywords=card_data.get("keywords", []),
                legalities=card_data.get("legalities", {}),
                games=card_data.get("games", []),
                reserved=card_data.get("reserved", False),
                foil=card_data.get("foil", False),
                nonfoil=card_data.get("nonfoil", True),
                finishes=card_data.get("finishes", []),
                oversized=card_data.get("oversized", False),
                promo=card_data.get("promo", False),
                reprint=card_data.get("reprint", False),
                variation=card_data.get("variation", False),
                set_id=card_data.get("set_id"),
                set_code=card_data.get("set", ""),
                set_name=card_data.get("set_name"),
                set_type=card_data.get("set_type"),
                set_uri=card_data.get("set_uri"),
                set_search_uri=card_data.get("set_search_uri"),
                scryfall_set_uri=card_data.get("scryfall_set_uri"),
                rulings_uri=card_data.get("rulings_uri"),
                prints_search_uri=card_data.get("prints_search_uri"),
                collector_number=card_data.get("collector_number", ""),
                digital=card_data.get("digital", False),
                rarity=card_data.get("rarity", "common"),
                flavor_text=card_data.get("flavor_text"),
                card_back_id=card_data.get("card_back_id"),
                artist=card_data.get("artist"),
                artist_ids=card_data.get("artist_ids", []),
                illustration_id=card_data.get("illustration_id"),
                border_color=card_data.get("border_color"),
                frame=card_data.get("frame"),
                security_stamp=card_data.get("security_stamp"),
                full_art=card_data.get("full_art", False),
                textless=card_data.get("textless", False),
                booster=card_data.get("booster", False),
                story_spotlight=card_data.get("story_spotlight", False),
                edhrec_rank=card_data.get("edhrec_rank"),
                penny_rank=card_data.get("penny_rank"),
                preview=card_data.get("preview", {}),
                prices=card_data.get("prices", {}),
                related_uris=card_data.get("related_uris", {}),
                purchase_uris=card_data.get("purchase_uris", {}),
                image_uris=card_data.get("image_uris", {}),
                card_faces=card_data.get("card_faces", [])
            )
            
            return card
            
        except Exception as e:
            logger.warning(f"Failed to convert card {card_data.get('name', 'unknown')}: {e}")
            return None
    
    async def import_cards_to_database(
        self, 
        cards_generator: AsyncGenerator[Dict[str, Any], None],
        batch_size: int = 1000,
        update_existing: bool = True
    ) -> BulkImportProgress:
        """
        Import cards from generator into database.
        
        Args:
            cards_generator: Generator yielding card data
            batch_size: Number of cards to process in each batch
            update_existing: Whether to update existing cards
        
        Returns:
            Import progress information
        """
        self.progress.current_operation = "Importing cards to database..."
        self._notify_progress()
        
        batch = []
        
        try:
            async for db in get_db():
                async for card_data in cards_generator:
                    # Convert to Card model
                    card = self._convert_scryfall_card_to_model(card_data)
                    if card is None:
                        self.progress.error_cards += 1
                        self.progress.errors.append(f"Failed to convert card: {card_data.get('name', 'unknown')}")
                        continue
                    
                    batch.append(card)
                    
                    # Process batch when it reaches the batch size
                    if len(batch) >= batch_size:
                        await self._process_card_batch(db, batch, update_existing)
                        batch = []
                        self._notify_progress()
                
                # Process remaining cards in final batch
                if batch:
                    await self._process_card_batch(db, batch, update_existing)
                    self._notify_progress()
                
                # Commit final transaction
                await db.commit()
                break  # Exit after first (and only) database session
        
        except Exception as e:
            error_msg = f"Database import failed: {e}"
            logger.error(error_msg)
            self.progress.errors.append(error_msg)
            raise BulkImportError(error_msg)
        
        self.progress.current_operation = "Import completed"
        self._notify_progress()
        
        logger.info(f"Import completed: {self.progress.imported_cards} imported, "
                   f"{self.progress.updated_cards} updated, {self.progress.skipped_cards} skipped, "
                   f"{self.progress.error_cards} errors")
        
        return self.progress
    
    async def _process_card_batch(
        self, 
        db: AsyncSession, 
        cards: List[Card], 
        update_existing: bool
    ):
        """Process a batch of cards."""
        for card in cards:
            try:
                # Check if card already exists
                result = await db.execute(select(Card).where(Card.id == card.id))
                existing_card = result.scalar_one_or_none()
                
                if existing_card:
                    if update_existing:
                        # Update existing card
                        for attr, value in card.__dict__.items():
                            if not attr.startswith('_'):
                                setattr(existing_card, attr, value)
                        self.progress.updated_cards += 1
                    else:
                        # Skip existing card
                        self.progress.skipped_cards += 1
                else:
                    # Add new card
                    db.add(card)
                    self.progress.imported_cards += 1
                
                self.progress.processed_cards += 1
                
            except Exception as e:
                self.progress.error_cards += 1
                error_msg = f"Error processing card {card.name}: {e}"
                self.progress.errors.append(error_msg)
                logger.warning(error_msg)
        
        # Commit batch
        try:
            await db.commit()
        except Exception as e:
            await db.rollback()
            error_msg = f"Failed to commit batch: {e}"
            logger.error(error_msg)
            raise BulkImportError(error_msg)
    
    async def full_import(
        self, 
        bulk_type: str = "default_cards",
        download_path: Optional[Path] = None,
        batch_size: int = 1000,
        update_existing: bool = True,
        cleanup_download: bool = True
    ) -> BulkImportProgress:
        """
        Perform complete bulk import process.
        
        Args:
            bulk_type: Type of bulk data to import
            download_path: Optional path for download file
            batch_size: Batch size for database operations
            update_existing: Whether to update existing cards
            cleanup_download: Whether to delete download file after import
        
        Returns:
            Import progress information
        """
        downloaded_file = None
        
        try:
            # Download bulk data
            downloaded_file = await self.download_bulk_data(bulk_type, download_path)
            
            # Parse and import cards
            cards_generator = self.parse_bulk_data_file(downloaded_file)
            await self.import_cards_to_database(cards_generator, batch_size, update_existing)
            
        except Exception as e:
            error_msg = f"Full import failed: {e}"
            logger.error(error_msg)
            self.progress.errors.append(error_msg)
            raise BulkImportError(error_msg)
        
        finally:
            # Cleanup download file if requested
            if cleanup_download and downloaded_file and downloaded_file.exists():
                try:
                    downloaded_file.unlink()
                    logger.info(f"Cleaned up download file: {downloaded_file}")
                except Exception as e:
                    logger.warning(f"Failed to cleanup download file: {e}")
        
        return self.progress

# Global instance for easy access
_bulk_import_service: Optional[BulkImportService] = None

def get_bulk_import_service() -> BulkImportService:
    """Get or create the global bulk import service instance."""
    global _bulk_import_service
    if _bulk_import_service is None:
        _bulk_import_service = BulkImportService()
    return _bulk_import_service
