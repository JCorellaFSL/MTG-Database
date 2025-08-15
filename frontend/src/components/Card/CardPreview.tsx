/**
 * CardPreview Component
 * 
 * Compact card preview showing essential information.
 * Used in search results, deck lists, and collection views.
 */

import React from 'react';
import { Card } from '../../services';
import CardImage from './CardImage';

interface CardPreviewProps {
  card: Card;
  showImage?: boolean;
  showSet?: boolean;
  showPrice?: boolean;
  showRarity?: boolean;
  className?: string;
  onClick?: () => void;
}

const CardPreview: React.FC<CardPreviewProps> = ({
  card,
  showImage = true,
  showSet = true,
  showPrice = true,
  showRarity = true,
  className = '',
  onClick
}) => {
  // Get mana cost symbols (simplified - would need proper mana symbol rendering)
  const renderManaCost = (manaCost?: string) => {
    if (!manaCost) return null;
    
    // Simple text representation for now
    // In a full implementation, this would render proper mana symbols
    return (
      <span className="text-sm font-mono bg-gray-100 px-2 py-1 rounded text-gray-700">
        {manaCost}
      </span>
    );
  };

  // Get rarity color
  const getRarityColor = (rarity: string) => {
    switch (rarity.toLowerCase()) {
      case 'common':
        return 'text-gray-600';
      case 'uncommon':
        return 'text-blue-600';
      case 'rare':
        return 'text-yellow-600';
      case 'mythic':
        return 'text-orange-600';
      default:
        return 'text-gray-600';
    }
  };

  // Get price display
  const getPrice = () => {
    const prices = card.prices;
    if (!prices) return null;
    
    const usd = prices.usd;
    if (usd && parseFloat(usd) > 0) {
      return `$${parseFloat(usd).toFixed(2)}`;
    }
    return null;
  };

  const handleClick = () => {
    if (onClick) {
      onClick();
    }
  };

  return (
    <div 
      className={`
        flex gap-3 p-3 rounded-lg border border-gray-200 hover:border-gray-300
        transition-all duration-200 hover:shadow-md
        ${onClick ? 'cursor-pointer hover:bg-gray-50' : ''}
        ${className}
      `}
      onClick={handleClick}
    >
      {/* Card Image */}
      {showImage && (
        <div className="flex-shrink-0">
          <CardImage
            card={card}
            size="small"
            showHover={false}
            onClick={onClick}
          />
        </div>
      )}

      {/* Card Information */}
      <div className="flex-1 min-w-0">
        {/* Name and Mana Cost */}
        <div className="flex items-start justify-between gap-2 mb-1">
          <h3 className="font-semibold text-gray-900 truncate text-lg">
            {card.name}
          </h3>
          {renderManaCost(card.mana_cost)}
        </div>

        {/* Type Line */}
        <p className="text-gray-600 text-sm mb-1 truncate">
          {card.type_line}
        </p>

        {/* Power/Toughness */}
        {card.power && card.toughness && (
          <p className="text-gray-600 text-sm mb-2">
            <span className="font-mono">{card.power}/{card.toughness}</span>
          </p>
        )}

        {/* Oracle Text Preview */}
        {card.oracle_text && (
          <p className="text-gray-700 text-sm mb-2 line-clamp-2">
            {card.oracle_text}
          </p>
        )}

        {/* Bottom Row: Set, Rarity, Price */}
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-3">
            {/* Set Information */}
            {showSet && (
              <span className="text-gray-500">
                {card.set_name} ({card.set_code?.toUpperCase()})
              </span>
            )}

            {/* Rarity */}
            {showRarity && (
              <span className={`font-medium capitalize ${getRarityColor(card.rarity)}`}>
                {card.rarity}
              </span>
            )}
          </div>

          {/* Price */}
          {showPrice && (
            <div className="text-right">
              {getPrice() ? (
                <span className="font-medium text-green-600">
                  {getPrice()}
                </span>
              ) : (
                <span className="text-gray-400 text-xs">
                  No price
                </span>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CardPreview;
