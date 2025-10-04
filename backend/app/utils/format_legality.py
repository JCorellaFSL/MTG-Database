"""
Format Legality Utilities for MTG Master Suite.

Provides helpers for checking card legality in various MTG formats.
"""

from typing import List, Dict, Optional, Set
from datetime import datetime, timedelta


# MTG Format definitions
STANDARD_FORMATS = ["standard"]
ETERNAL_FORMATS = ["vintage", "legacy"]
NON_ROTATING_FORMATS = ["modern", "pioneer", "explorer", "historic", "timeless"]
COMMANDER_FORMATS = ["commander", "duel", "brawl", "standardbrawl"]
LIMITED_FORMATS = ["limited"]
PAUPER_FORMATS = ["pauper", "paupercommander"]

ALL_FORMATS = (
    STANDARD_FORMATS + 
    ETERNAL_FORMATS + 
    NON_ROTATING_FORMATS + 
    COMMANDER_FORMATS + 
    LIMITED_FORMATS + 
    PAUPER_FORMATS
)


class FormatLegalityChecker:
    """Utility class for checking format legality."""
    
    @staticmethod
    def is_legal(legalities: Dict[str, str], format_name: str) -> bool:
        """
        Check if a card is legal in a specific format.
        
        Args:
            legalities: Dictionary of format legalities from card data
            format_name: Name of the format to check
            
        Returns:
            True if card is legal in the format
        """
        if not legalities:
            return False
        
        format_name = format_name.lower()
        return legalities.get(format_name) == "legal"
    
    @staticmethod
    def is_banned(legalities: Dict[str, str], format_name: str) -> bool:
        """Check if a card is banned in a specific format."""
        if not legalities:
            return False
        
        format_name = format_name.lower()
        return legalities.get(format_name) == "banned"
    
    @staticmethod
    def is_restricted(legalities: Dict[str, str], format_name: str) -> bool:
        """Check if a card is restricted in a specific format."""
        if not legalities:
            return False
        
        format_name = format_name.lower()
        return legalities.get(format_name) == "restricted"
    
    @staticmethod
    def get_legal_formats(legalities: Dict[str, str]) -> List[str]:
        """
        Get list of all formats where the card is legal.
        
        Args:
            legalities: Dictionary of format legalities
            
        Returns:
            List of format names where card is legal
        """
        if not legalities:
            return []
        
        return [
            format_name
            for format_name, status in legalities.items()
            if status == "legal"
        ]
    
    @staticmethod
    def get_format_restrictions(legalities: Dict[str, str]) -> Dict[str, str]:
        """
        Get all format restrictions (banned, restricted, not_legal).
        
        Args:
            legalities: Dictionary of format legalities
            
        Returns:
            Dictionary of format restrictions
        """
        if not legalities:
            return {}
        
        return {
            format_name: status
            for format_name, status in legalities.items()
            if status != "legal"
        }
    
    @staticmethod
    def is_format_rotating(format_name: str) -> bool:
        """Check if a format has set rotation."""
        return format_name.lower() in STANDARD_FORMATS
    
    @staticmethod
    def get_format_type(format_name: str) -> str:
        """
        Get the type/category of a format.
        
        Returns: 'standard', 'eternal', 'non-rotating', 'commander', 'limited', 'pauper', or 'unknown'
        """
        format_name = format_name.lower()
        
        if format_name in STANDARD_FORMATS:
            return "standard"
        elif format_name in ETERNAL_FORMATS:
            return "eternal"
        elif format_name in NON_ROTATING_FORMATS:
            return "non-rotating"
        elif format_name in COMMANDER_FORMATS:
            return "commander"
        elif format_name in LIMITED_FORMATS:
            return "limited"
        elif format_name in PAUPER_FORMATS:
            return "pauper"
        else:
            return "unknown"


class DeckLegalityChecker:
    """Utility class for checking deck legality in formats."""
    
    @staticmethod
    def check_deck_legality(
        cards: List[Dict],
        format_name: str,
        is_commander: bool = False
    ) -> Dict[str, any]:
        """
        Check if a deck is legal in a specific format.
        
        Args:
            cards: List of card dictionaries with 'legalities' and 'name' fields
            format_name: Format to check against
            is_commander: Whether this is a Commander deck
            
        Returns:
            Dictionary with legality status and issues
        """
        issues = []
        illegal_cards = []
        restricted_violations = []
        banned_cards = []
        
        # Count card copies
        card_counts: Dict[str, int] = {}
        
        for card in cards:
            name = card.get("name", "Unknown")
            legalities = card.get("legalities", {})
            quantity = card.get("quantity", 1)
            
            # Check card legality
            if FormatLegalityChecker.is_banned(legalities, format_name):
                banned_cards.append(name)
            elif not FormatLegalityChecker.is_legal(legalities, format_name):
                illegal_cards.append(name)
            
            # Count copies
            if name not in ["Plains", "Island", "Swamp", "Mountain", "Forest"]:  # Basic lands
                card_counts[name] = card_counts.get(name, 0) + quantity
        
        # Check copy limits
        max_copies = 1 if is_commander else 4
        for name, count in card_counts.items():
            if count > max_copies:
                if FormatLegalityChecker.is_restricted({"format": "restricted"}, format_name):
                    restricted_violations.append(f"{name} ({count} copies, max 1)")
                else:
                    issues.append(f"{name} has {count} copies (max {max_copies})")
        
        # Compile results
        is_legal = not (illegal_cards or banned_cards or issues or restricted_violations)
        
        result = {
            "is_legal": is_legal,
            "format": format_name,
            "illegal_cards": illegal_cards,
            "banned_cards": banned_cards,
            "copy_violations": issues,
            "restricted_violations": restricted_violations
        }
        
        return result


def get_all_formats() -> List[Dict[str, str]]:
    """
    Get list of all supported MTG formats with metadata.
    
    Returns:
        List of format dictionaries
    """
    formats = []
    
    for format_name in ALL_FORMATS:
        formats.append({
            "name": format_name,
            "type": FormatLegalityChecker.get_format_type(format_name),
            "is_rotating": FormatLegalityChecker.is_format_rotating(format_name)
        })
    
    return formats

