"""
Deck Analysis Service for MTG Master Suite.

Provides comprehensive deck analysis including mana curve, color distribution,
statistics, and format validation.
"""

from typing import Dict, List, Any, Tuple
from collections import Counter
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ..models.deck import Deck, DeckCard
from ..models.card import Card
from ..utils.format_legality import FormatLegalityChecker, DeckLegalityChecker


class DeckAnalyzer:
    """Comprehensive deck analysis service."""
    
    def __init__(self, deck: Deck):
        self.deck = deck
        self.main_deck_cards = [dc for dc in deck.deck_cards if not dc.is_sideboard]
        self.sideboard_cards = [dc for dc in deck.deck_cards if dc.is_sideboard]
    
    def get_mana_curve(self) -> Dict[str, int]:
        """
        Calculate mana curve distribution.
        
        Returns:
            Dictionary mapping CMC to card count
        """
        curve = {}
        
        for deck_card in self.main_deck_cards:
            if deck_card.card and not deck_card.card.is_land:
                cmc = int(deck_card.card.cmc) if deck_card.card.cmc else 0
                # Cap at 7+ for curve display
                cmc_key = str(cmc) if cmc < 7 else "7+"
                curve[cmc_key] = curve.get(cmc_key, 0) + deck_card.quantity
        
        # Ensure all CMC values 0-7+ are present
        for i in range(8):
            key = str(i) if i < 7 else "7+"
            if key not in curve:
                curve[key] = 0
        
        return dict(sorted(curve.items(), key=lambda x: (x[0] == "7+", int(x[0]) if x[0] != "7+" else 7)))
    
    def get_average_cmc(self) -> float:
        """Calculate average converted mana cost (excluding lands)."""
        total_cmc = 0
        total_cards = 0
        
        for deck_card in self.main_deck_cards:
            if deck_card.card and not deck_card.card.is_land:
                total_cmc += (deck_card.card.cmc or 0) * deck_card.quantity
                total_cards += deck_card.quantity
        
        return round(total_cmc / total_cards, 2) if total_cards > 0 else 0.0
    
    def get_color_distribution(self) -> Dict[str, Any]:
        """
        Analyze deck color distribution.
        
        Returns:
            Dictionary with color counts and percentages
        """
        color_counts = {"W": 0, "U": 0, "B": 0, "R": 0, "G": 0, "C": 0}
        color_identity = set()
        total_non_land = 0
        
        for deck_card in self.main_deck_cards:
            if deck_card.card:
                # Track color identity
                if deck_card.card.color_identity:
                    for color in deck_card.card.color_identity:
                        color_identity.add(color)
                
                # Count mana symbols in cost (non-lands only)
                if not deck_card.card.is_land and deck_card.card.colors:
                    for color in deck_card.card.colors:
                        color_counts[color] = color_counts.get(color, 0) + deck_card.quantity
                    total_non_land += deck_card.quantity
                elif not deck_card.card.is_land and not deck_card.card.colors:
                    color_counts["C"] += deck_card.quantity
                    total_non_land += deck_card.quantity
        
        # Calculate percentages
        color_percentages = {}
        if total_non_land > 0:
            for color, count in color_counts.items():
                color_percentages[color] = round((count / total_non_land) * 100, 1)
        
        return {
            "color_counts": color_counts,
            "color_percentages": color_percentages,
            "color_identity": sorted(list(color_identity)),
            "is_monocolor": len(color_identity) == 1,
            "is_multicolor": len(color_identity) > 1,
            "is_colorless": len(color_identity) == 0
        }
    
    def get_type_distribution(self) -> Dict[str, int]:
        """
        Analyze card type distribution.
        
        Returns:
            Dictionary mapping card types to counts
        """
        type_counts = {
            "Creature": 0,
            "Instant": 0,
            "Sorcery": 0,
            "Enchantment": 0,
            "Artifact": 0,
            "Planeswalker": 0,
            "Land": 0,
            "Other": 0
        }
        
        for deck_card in self.main_deck_cards:
            if deck_card.card and deck_card.card.type_line:
                type_line = deck_card.card.type_line
                
                # Check for each type
                found = False
                for card_type in ["Creature", "Instant", "Sorcery", "Enchantment", 
                                 "Artifact", "Planeswalker", "Land"]:
                    if card_type in type_line:
                        type_counts[card_type] += deck_card.quantity
                        found = True
                        break
                
                if not found:
                    type_counts["Other"] += deck_card.quantity
        
        return type_counts
    
    def get_rarity_distribution(self) -> Dict[str, int]:
        """Analyze rarity distribution."""
        rarity_counts = {"common": 0, "uncommon": 0, "rare": 0, "mythic": 0}
        
        for deck_card in self.main_deck_cards:
            if deck_card.card and deck_card.card.rarity:
                rarity = deck_card.card.rarity.lower()
                if rarity in rarity_counts:
                    rarity_counts[rarity] += deck_card.quantity
        
        return rarity_counts
    
    def get_creature_stats(self) -> Dict[str, Any]:
        """Analyze creature statistics."""
        total_creatures = 0
        total_power = 0
        total_toughness = 0
        power_values = []
        toughness_values = []
        
        for deck_card in self.main_deck_cards:
            if deck_card.card and deck_card.card.is_creature:
                total_creatures += deck_card.quantity
                
                # Parse power/toughness (skip if contains * or X)
                if deck_card.card.power and deck_card.card.power.isdigit():
                    power = int(deck_card.card.power)
                    total_power += power * deck_card.quantity
                    power_values.extend([power] * deck_card.quantity)
                
                if deck_card.card.toughness and deck_card.card.toughness.isdigit():
                    toughness = int(deck_card.card.toughness)
                    total_toughness += toughness * deck_card.quantity
                    toughness_values.extend([toughness] * deck_card.quantity)
        
        avg_power = round(total_power / len(power_values), 2) if power_values else 0
        avg_toughness = round(total_toughness / len(toughness_values), 2) if toughness_values else 0
        
        return {
            "total_creatures": total_creatures,
            "average_power": avg_power,
            "average_toughness": avg_toughness,
            "max_power": max(power_values) if power_values else 0,
            "max_toughness": max(toughness_values) if toughness_values else 0
        }
    
    def get_keyword_analysis(self) -> Dict[str, int]:
        """Analyze keyword ability frequency."""
        keyword_counts = Counter()
        
        for deck_card in self.main_deck_cards:
            if deck_card.card and deck_card.card.keywords:
                for keyword in deck_card.card.keywords:
                    keyword_counts[keyword] += deck_card.quantity
        
        # Return top 10 most common keywords
        return dict(keyword_counts.most_common(10))
    
    def get_land_analysis(self) -> Dict[str, Any]:
        """Analyze land composition."""
        total_lands = 0
        basic_lands = 0
        dual_lands = 0
        utility_lands = 0
        
        basic_land_names = ["Plains", "Island", "Swamp", "Mountain", "Forest"]
        
        for deck_card in self.main_deck_cards:
            if deck_card.card and deck_card.card.is_land:
                total_lands += deck_card.quantity
                
                if deck_card.card.name in basic_land_names:
                    basic_lands += deck_card.quantity
                elif deck_card.card.colors and len(deck_card.card.colors) > 1:
                    dual_lands += deck_card.quantity
                else:
                    utility_lands += deck_card.quantity
        
        total_cards = sum(dc.quantity for dc in self.main_deck_cards)
        land_percentage = round((total_lands / total_cards) * 100, 1) if total_cards > 0 else 0
        
        return {
            "total_lands": total_lands,
            "basic_lands": basic_lands,
            "dual_lands": dual_lands,
            "utility_lands": utility_lands,
            "land_percentage": land_percentage
        }
    
    def get_mana_base_suggestions(self) -> List[str]:
        """Suggest mana base improvements."""
        suggestions = []
        color_dist = self.get_color_distribution()
        land_analysis = self.get_land_analysis()
        
        # Check land percentage
        if land_analysis["land_percentage"] < 33:
            suggestions.append("Consider adding more lands. Standard decks typically run 24-26 lands.")
        elif land_analysis["land_percentage"] > 45:
            suggestions.append("You might have too many lands. Consider cutting some for more spells.")
        
        # Check color distribution
        if color_dist["is_multicolor"]:
            if land_analysis["dual_lands"] == 0:
                suggestions.append("Your deck is multicolor but has no dual lands. Add some for better mana fixing.")
            
            color_id = color_dist["color_identity"]
            if len(color_id) >= 3:
                suggestions.append(f"Your {len(color_id)}-color deck needs strong mana fixing. Consider fetch lands and shock lands.")
        
        # Check basic land ratio
        if color_dist["is_monocolor"] and land_analysis["basic_lands"] < 15:
            suggestions.append("Monocolor decks can safely run more basic lands for consistency.")
        
        return suggestions
    
    def validate_format(self, format_name: str) -> Dict[str, Any]:
        """
        Validate deck against format rules.
        
        Args:
            format_name: Format to validate against
            
        Returns:
            Validation result with errors and warnings
        """
        cards_for_validation = []
        for deck_card in self.main_deck_cards:
            if deck_card.card:
                cards_for_validation.append({
                    "name": deck_card.card.name,
                    "quantity": deck_card.quantity,
                    "legalities": deck_card.card.legalities
                })
        
        is_commander = format_name.lower() in ["commander", "duel", "brawl"]
        result = DeckLegalityChecker.check_deck_legality(
            cards_for_validation,
            format_name,
            is_commander=is_commander
        )
        
        # Add deck size validation
        total_cards = sum(dc.quantity for dc in self.main_deck_cards)
        
        if is_commander:
            if total_cards != 100:
                result["copy_violations"].append(f"Commander deck must have exactly 100 cards (found {total_cards})")
        else:
            if total_cards < 60:
                result["copy_violations"].append(f"Deck must have at least 60 cards (found {total_cards})")
        
        return result
    
    def get_comprehensive_analysis(self) -> Dict[str, Any]:
        """Get all analysis results in one call."""
        return {
            "basic_stats": {
                "total_cards": sum(dc.quantity for dc in self.main_deck_cards),
                "sideboard_cards": sum(dc.quantity for dc in self.sideboard_cards),
                "average_cmc": self.get_average_cmc(),
            },
            "mana_curve": self.get_mana_curve(),
            "color_distribution": self.get_color_distribution(),
            "type_distribution": self.get_type_distribution(),
            "rarity_distribution": self.get_rarity_distribution(),
            "creature_stats": self.get_creature_stats(),
            "keyword_analysis": self.get_keyword_analysis(),
            "land_analysis": self.get_land_analysis(),
            "mana_base_suggestions": self.get_mana_base_suggestions()
        }


async def analyze_deck(deck_id: int, db: AsyncSession) -> Dict[str, Any]:
    """
    Analyze a deck by ID.
    
    Args:
        deck_id: Deck ID to analyze
        db: Database session
        
    Returns:
        Comprehensive analysis results
    """
    result = await db.execute(
        select(Deck)
        .options(selectinload(Deck.deck_cards).selectinload(DeckCard.card))
        .where(Deck.id == deck_id)
    )
    deck = result.scalar_one_or_none()
    
    if not deck:
        return None
    
    analyzer = DeckAnalyzer(deck)
    return analyzer.get_comprehensive_analysis()

