/**
 * CardDetail Component
 * 
 * Full card detail view showing all card information.
 * Used in modals, dedicated card pages, and detailed views.
 */

import React, { useState } from 'react';
import { Card } from '../../services';
import CardImage from './CardImage';

interface CardDetailProps {
  card: Card;
  className?: string;
  showFullImage?: boolean;
}

const CardDetail: React.FC<CardDetailProps> = ({
  card,
  className = '',
  showFullImage = true
}) => {
  const [activeTab, setActiveTab] = useState<'details' | 'legalities' | 'prices'>('details');

  // Render mana cost with symbols
  const renderManaCost = (manaCost?: string) => {
    if (!manaCost) return <span className="text-gray-500">—</span>;
    
    // Simple text representation for now
    return (
      <span className="font-mono bg-gray-100 px-3 py-1 rounded-md text-gray-800">
        {manaCost}
      </span>
    );
  };

  // Render color identity
  const renderColorIdentity = (colors?: string[]) => {
    if (!colors || colors.length === 0) return <span className="text-gray-500">Colorless</span>;
    
    const colorNames = {
      'W': 'White',
      'U': 'Blue', 
      'B': 'Black',
      'R': 'Red',
      'G': 'Green'
    };

    return (
      <div className="flex gap-1">
        {colors.map(color => (
          <span 
            key={color}
            className="w-6 h-6 rounded-full text-white text-xs flex items-center justify-center font-bold"
            style={{
              backgroundColor: 
                color === 'W' ? '#FFFBD5' :
                color === 'U' ? '#0E68AB' :
                color === 'B' ? '#150B00' :
                color === 'R' ? '#D3202A' :
                color === 'G' ? '#00733E' : '#999'
            }}
            title={colorNames[color as keyof typeof colorNames] || color}
          >
            {color}
          </span>
        ))}
      </div>
    );
  };

  // Render legalities
  const renderLegalities = () => {
    if (!card.legalities) return <p className="text-gray-500">No legality information available.</p>;

    const legalityColors = {
      legal: 'text-green-600 bg-green-100',
      not_legal: 'text-red-600 bg-red-100',
      banned: 'text-red-800 bg-red-200',
      restricted: 'text-yellow-700 bg-yellow-100'
    };

    return (
      <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
        {Object.entries(card.legalities).map(([format, status]) => (
          <div key={format} className="flex justify-between items-center p-2 border rounded">
            <span className="font-medium capitalize">{format.replace('_', ' ')}</span>
            <span className={`px-2 py-1 rounded text-xs font-medium ${legalityColors[status as keyof typeof legalityColors] || 'text-gray-600 bg-gray-100'}`}>
              {status.replace('_', ' ')}
            </span>
          </div>
        ))}
      </div>
    );
  };

  // Render prices
  const renderPrices = () => {
    if (!card.prices) return <p className="text-gray-500">No pricing information available.</p>;

    const priceEntries = Object.entries(card.prices).filter(([_, price]) => price && parseFloat(price) > 0);
    
    if (priceEntries.length === 0) {
      return <p className="text-gray-500">No current prices available.</p>;
    }

    return (
      <div className="grid grid-cols-2 gap-4">
        {priceEntries.map(([currency, price]) => (
          <div key={currency} className="p-3 border rounded-lg">
            <div className="text-sm text-gray-600 capitalize mb-1">
              {currency.replace('_', ' ')}
            </div>
            <div className="text-lg font-semibold text-green-600">
              {currency.includes('tix') ? `${price} Tix` : `$${parseFloat(price).toFixed(2)}`}
            </div>
          </div>
        ))}
      </div>
    );
  };

  // Tab navigation
  const tabs = [
    { id: 'details', label: 'Details' },
    { id: 'legalities', label: 'Legalities' },
    { id: 'prices', label: 'Prices' }
  ];

  return (
    <div className={`bg-white rounded-lg shadow-lg overflow-hidden ${className}`}>
      <div className="md:flex">
        {/* Card Image */}
        {showFullImage && (
          <div className="md:w-1/3 flex-shrink-0 p-4">
            <CardImage
              card={card}
              size="large"
              showHover={false}
              lazy={false}
              className="mx-auto"
            />
          </div>
        )}

        {/* Card Information */}
        <div className="flex-1 p-6">
          {/* Header */}
          <div className="mb-6">
            <div className="flex items-start justify-between mb-2">
              <h1 className="text-2xl font-bold text-gray-900">{card.name}</h1>
              {renderManaCost(card.mana_cost)}
            </div>
            
            <p className="text-lg text-gray-700 mb-2">{card.type_line}</p>
            
            {/* Power/Toughness or Loyalty */}
            {card.power && card.toughness && (
              <p className="text-lg font-mono text-gray-800">
                {card.power}/{card.toughness}
              </p>
            )}
          </div>

          {/* Oracle Text */}
          {card.oracle_text && (
            <div className="mb-6">
              <h3 className="text-lg font-semibold mb-2">Oracle Text</h3>
              <div className="bg-gray-50 p-4 rounded-lg">
                <p className="text-gray-800 whitespace-pre-line">{card.oracle_text}</p>
              </div>
            </div>
          )}

          {/* Flavor Text */}
          {card.flavor_text && (
            <div className="mb-6">
              <h3 className="text-lg font-semibold mb-2">Flavor Text</h3>
              <div className="bg-amber-50 p-4 rounded-lg border-l-4 border-amber-200">
                <p className="text-gray-700 italic">{card.flavor_text}</p>
              </div>
            </div>
          )}

          {/* Tab Navigation */}
          <div className="border-b border-gray-200 mb-4">
            <nav className="-mb-px flex space-x-8">
              {tabs.map(tab => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`py-2 px-1 border-b-2 font-medium text-sm ${
                    activeTab === tab.id
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </nav>
          </div>

          {/* Tab Content */}
          <div className="min-h-[200px]">
            {activeTab === 'details' && (
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Card Details</h4>
                    <dl className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <dt className="text-gray-600">Mana Cost:</dt>
                        <dd>{renderManaCost(card.mana_cost)}</dd>
                      </div>
                      <div className="flex justify-between">
                        <dt className="text-gray-600">CMC:</dt>
                        <dd className="font-mono">{card.cmc || 0}</dd>
                      </div>
                      <div className="flex justify-between">
                        <dt className="text-gray-600">Colors:</dt>
                        <dd>{renderColorIdentity(card.colors)}</dd>
                      </div>
                      <div className="flex justify-between">
                        <dt className="text-gray-600">Color Identity:</dt>
                        <dd>{renderColorIdentity(card.color_identity)}</dd>
                      </div>
                      <div className="flex justify-between">
                        <dt className="text-gray-600">Rarity:</dt>
                        <dd className="capitalize font-medium">{card.rarity}</dd>
                      </div>
                    </dl>
                  </div>

                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Set Information</h4>
                    <dl className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <dt className="text-gray-600">Set:</dt>
                        <dd>{card.set_name}</dd>
                      </div>
                      <div className="flex justify-between">
                        <dt className="text-gray-600">Set Code:</dt>
                        <dd className="font-mono uppercase">{card.set_code}</dd>
                      </div>
                      <div className="flex justify-between">
                        <dt className="text-gray-600">Collector Number:</dt>
                        <dd className="font-mono">{card.collector_number}</dd>
                      </div>
                      <div className="flex justify-between">
                        <dt className="text-gray-600">Artist:</dt>
                        <dd>{card.artist || 'Unknown'}</dd>
                      </div>
                      <div className="flex justify-between">
                        <dt className="text-gray-600">Released:</dt>
                        <dd>{card.released_at || 'Unknown'}</dd>
                      </div>
                    </dl>
                  </div>
                </div>

                {/* Keywords */}
                {card.keywords && card.keywords.length > 0 && (
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Keywords</h4>
                    <div className="flex flex-wrap gap-2">
                      {card.keywords.map(keyword => (
                        <span key={keyword} className="px-2 py-1 bg-blue-100 text-blue-800 text-sm rounded">
                          {keyword}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {activeTab === 'legalities' && renderLegalities()}
            {activeTab === 'prices' && renderPrices()}
          </div>
        </div>
      </div>
    </div>
  );
};

export default CardDetail;
