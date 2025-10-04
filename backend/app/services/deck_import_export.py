"""
Deck Import/Export Service for MTG Master Suite.

Supports various deck formats including text lists, MTGO, MTG Arena, and JSON.
"""

from typing import List, Dict, Any, Tuple
import re
import json
from io import StringIO


class DeckFormatError(Exception):
    """Raised when deck format is invalid or unsupported."""
    pass


class DeckImportExport:
    """Handle importing and exporting decks in various formats."""
    
    @staticmethod
    def parse_text_list(text: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Parse a text-based deck list.
        
        Supports formats:
        - "4 Lightning Bolt"
        - "4x Lightning Bolt"
        - "Lightning Bolt x4"
        
        Args:
            text: Deck list as text
            
        Returns:
            Tuple of (main_deck, sideboard) card lists
        """
        main_deck = []
        sideboard = []
        current_section = main_deck
        
        for line in text.strip().split('\n'):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#') or line.startswith('//'):
                continue
            
            # Check for sideboard marker
            if line.lower() in ['sideboard', 'sideboard:', 'sb:', 'side:']:
                current_section = sideboard
                continue
            
            # Parse card entry
            # Patterns: "4 Card Name", "4x Card Name", "Card Name x4"
            patterns = [
                r'^(\d+)x?\s+(.+)$',  # "4 Card Name" or "4x Card Name"
                r'^(.+)\s+x(\d+)$',    # "Card Name x4"
            ]
            
            matched = False
            for pattern in patterns:
                match = re.match(pattern, line, re.IGNORECASE)
                if match:
                    if pattern == patterns[0]:
                        quantity, card_name = match.groups()
                    else:
                        card_name, quantity = match.groups()
                    
                    current_section.append({
                        "name": card_name.strip(),
                        "quantity": int(quantity)
                    })
                    matched = True
                    break
            
            # If no quantity specified, assume 1
            if not matched:
                current_section.append({
                    "name": line,
                    "quantity": 1
                })
        
        return main_deck, sideboard
    
    @staticmethod
    def parse_mtgo_format(text: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Parse MTGO (.dec) format.
        
        Format:
        4 [SET] Card Name
        
        Args:
            text: MTGO deck list
            
        Returns:
            Tuple of (main_deck, sideboard) card lists
        """
        main_deck = []
        sideboard = []
        current_section = main_deck
        
        for line in text.strip().split('\n'):
            line = line.strip()
            
            if not line:
                continue
            
            # Check for sideboard marker
            if line.lower() in ['sideboard', 'sb']:
                current_section = sideboard
                continue
            
            # Parse MTGO format: "4 [DOM] Lightning Bolt"
            match = re.match(r'^(\d+)\s+(?:\[([^\]]+)\])?\s*(.+)$', line)
            if match:
                quantity, set_code, card_name = match.groups()
                current_section.append({
                    "name": card_name.strip(),
                    "quantity": int(quantity),
                    "set": set_code.strip() if set_code else None
                })
        
        return main_deck, sideboard
    
    @staticmethod
    def parse_arena_format(text: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Parse MTG Arena format.
        
        Format:
        4 Card Name (SET) 123
        
        Args:
            text: Arena deck list
            
        Returns:
            Tuple of (main_deck, sideboard) card lists
        """
        main_deck = []
        sideboard = []
        
        # Arena format uses "Deck" and "Sideboard" headers
        sections = {'Deck': main_deck, 'Sideboard': sideboard}
        current_section = main_deck
        
        for line in text.strip().split('\n'):
            line = line.strip()
            
            if not line:
                continue
            
            # Check for section headers
            if line in sections:
                current_section = sections[line]
                continue
            
            # Parse Arena format: "4 Lightning Bolt (LEA) 123"
            match = re.match(r'^(\d+)\s+([^(]+)(?:\(([^)]+)\))?\s*(\d+)?', line)
            if match:
                quantity, card_name, set_code, collector_number = match.groups()
                current_section.append({
                    "name": card_name.strip(),
                    "quantity": int(quantity),
                    "set": set_code.strip() if set_code else None,
                    "collector_number": collector_number.strip() if collector_number else None
                })
        
        return main_deck, sideboard
    
    @staticmethod
    def detect_format(text: str) -> str:
        """
        Detect deck list format.
        
        Args:
            text: Deck list text
            
        Returns:
            Format type: 'mtgo', 'arena', 'text', or 'unknown'
        """
        # Check for Arena format (has parentheses with set codes)
        if re.search(r'\([A-Z0-9]{3,4}\)\s*\d+', text):
            return 'arena'
        
        # Check for MTGO format (has square brackets with set codes)
        if re.search(r'\[([^\]]+)\]', text):
            return 'mtgo'
        
        # Check for text list format
        if re.search(r'^\d+x?\s+\w+', text, re.MULTILINE):
            return 'text'
        
        return 'unknown'
    
    @staticmethod
    def import_deck(text: str, format_hint: str = None) -> Dict[str, Any]:
        """
        Import deck from text.
        
        Args:
            text: Deck list text
            format_hint: Optional format hint ('text', 'mtgo', 'arena')
            
        Returns:
            Dictionary with main_deck and sideboard lists
        """
        if not text or not text.strip():
            raise DeckFormatError("Empty deck list")
        
        # Detect format if not provided
        if not format_hint:
            format_hint = DeckImportExport.detect_format(text)
        
        # Parse based on format
        if format_hint == 'mtgo':
            main_deck, sideboard = DeckImportExport.parse_mtgo_format(text)
        elif format_hint == 'arena':
            main_deck, sideboard = DeckImportExport.parse_arena_format(text)
        else:
            main_deck, sideboard = DeckImportExport.parse_text_list(text)
        
        return {
            "main_deck": main_deck,
            "sideboard": sideboard,
            "format_detected": format_hint
        }
    
    @staticmethod
    def export_text_list(deck: Dict[str, Any]) -> str:
        """
        Export deck to text list format.
        
        Args:
            deck: Deck dictionary with main_deck and sideboard
            
        Returns:
            Text representation of deck
        """
        lines = []
        
        # Add deck name if available
        if deck.get("name"):
            lines.append(f"// {deck['name']}")
            lines.append("")
        
        # Add main deck
        for card in deck.get("main_deck", []):
            lines.append(f"{card['quantity']} {card['name']}")
        
        # Add sideboard if present
        if deck.get("sideboard"):
            lines.append("")
            lines.append("Sideboard:")
            for card in deck["sideboard"]:
                lines.append(f"{card['quantity']} {card['name']}")
        
        return '\n'.join(lines)
    
    @staticmethod
    def export_mtgo_format(deck: Dict[str, Any]) -> str:
        """
        Export deck to MTGO format.
        
        Args:
            deck: Deck dictionary with main_deck and sideboard
            
        Returns:
            MTGO formatted deck list
        """
        lines = []
        
        # Add main deck
        for card in deck.get("main_deck", []):
            set_code = f"[{card['set']}] " if card.get('set') else ""
            lines.append(f"{card['quantity']} {set_code}{card['name']}")
        
        # Add sideboard
        if deck.get("sideboard"):
            lines.append("")
            lines.append("Sideboard")
            for card in deck["sideboard"]:
                set_code = f"[{card['set']}] " if card.get('set') else ""
                lines.append(f"{card['quantity']} {set_code}{card['name']}")
        
        return '\n'.join(lines)
    
    @staticmethod
    def export_arena_format(deck: Dict[str, Any]) -> str:
        """
        Export deck to Arena format.
        
        Args:
            deck: Deck dictionary with main_deck and sideboard
            
        Returns:
            Arena formatted deck list
        """
        lines = ["Deck"]
        
        # Add main deck
        for card in deck.get("main_deck", []):
            set_info = f" ({card['set']}) {card.get('collector_number', '')}" if card.get('set') else ""
            lines.append(f"{card['quantity']} {card['name']}{set_info}")
        
        # Add sideboard
        if deck.get("sideboard"):
            lines.append("")
            lines.append("Sideboard")
            for card in deck["sideboard"]:
                set_info = f" ({card['set']}) {card.get('collector_number', '')}" if card.get('set') else ""
                lines.append(f"{card['quantity']} {card['name']}{set_info}")
        
        return '\n'.join(lines)
    
    @staticmethod
    def export_json(deck: Dict[str, Any]) -> str:
        """
        Export deck to JSON format.
        
        Args:
            deck: Deck dictionary
            
        Returns:
            JSON string representation
        """
        return json.dumps(deck, indent=2)
    
    @staticmethod
    def export_deck(deck: Dict[str, Any], format_type: str = 'text') -> str:
        """
        Export deck in specified format.
        
        Args:
            deck: Deck dictionary
            format_type: Export format ('text', 'mtgo', 'arena', 'json')
            
        Returns:
            Formatted deck string
        """
        format_type = format_type.lower()
        
        if format_type == 'mtgo':
            return DeckImportExport.export_mtgo_format(deck)
        elif format_type == 'arena':
            return DeckImportExport.export_arena_format(deck)
        elif format_type == 'json':
            return DeckImportExport.export_json(deck)
        else:
            return DeckImportExport.export_text_list(deck)

