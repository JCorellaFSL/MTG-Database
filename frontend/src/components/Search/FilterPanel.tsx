/**
 * FilterPanel Component
 * 
 * Advanced search filters for MTG cards including colors, mana cost,
 * rarity, set, type, and more.
 */

import React, { useState, useEffect } from 'react';

// Filter interfaces
export interface SearchFilters {
  colors?: string[];
  colorRequirement?: 'any' | 'all' | 'exactly';
  minCmc?: number;
  maxCmc?: number;
  types?: string[];
  subtypes?: string[];
  rarity?: string[];
  sets?: string[];
  formats?: string[];
  keywords?: string[];
  power?: string;
  toughness?: string;
  artist?: string;
  flavorText?: string;
}

interface FilterPanelProps {
  filters: SearchFilters;
  onFiltersChange: (filters: SearchFilters) => void;
  onReset: () => void;
  className?: string;
  isCollapsed?: boolean;
  onToggleCollapse?: () => void;
}

const FilterPanel: React.FC<FilterPanelProps> = ({
  filters,
  onFiltersChange,
  onReset,
  className = '',
  isCollapsed = false,
  onToggleCollapse
}) => {
  const [localFilters, setLocalFilters] = useState<SearchFilters>(filters);

  // Update local filters when props change
  useEffect(() => {
    setLocalFilters(filters);
  }, [filters]);

  // Apply filters with debouncing
  const applyFilters = (newFilters: SearchFilters) => {
    setLocalFilters(newFilters);
    onFiltersChange(newFilters);
  };

  // Color selection
  const colors = [
    { code: 'W', name: 'White', color: '#FFFBD5' },
    { code: 'U', name: 'Blue', color: '#0E68AB' },
    { code: 'B', name: 'Black', color: '#150B00' },
    { code: 'R', name: 'Red', color: '#D3202A' },
    { code: 'G', name: 'Green', color: '#00733E' },
  ];

  const toggleColor = (colorCode: string) => {
    const currentColors = localFilters.colors || [];
    const newColors = currentColors.includes(colorCode)
      ? currentColors.filter(c => c !== colorCode)
      : [...currentColors, colorCode];
    
    applyFilters({ ...localFilters, colors: newColors });
  };

  // Common card types
  const cardTypes = [
    'Creature', 'Instant', 'Sorcery', 'Artifact', 'Enchantment',
    'Planeswalker', 'Land', 'Tribal', 'Battle'
  ];

  const toggleType = (type: string) => {
    const currentTypes = localFilters.types || [];
    const newTypes = currentTypes.includes(type)
      ? currentTypes.filter(t => t !== type)
      : [...currentTypes, type];
    
    applyFilters({ ...localFilters, types: newTypes });
  };

  // Rarity options
  const rarities = ['common', 'uncommon', 'rare', 'mythic'];

  const toggleRarity = (rarity: string) => {
    const currentRarities = localFilters.rarity || [];
    const newRarities = currentRarities.includes(rarity)
      ? currentRarities.filter(r => r !== rarity)
      : [...currentRarities, rarity];
    
    applyFilters({ ...localFilters, rarity: newRarities });
  };

  // Format options
  const formats = [
    'standard', 'pioneer', 'modern', 'legacy', 'vintage',
    'commander', 'brawl', 'historic', 'alchemy', 'pauper'
  ];

  const toggleFormat = (format: string) => {
    const currentFormats = localFilters.formats || [];
    const newFormats = currentFormats.includes(format)
      ? currentFormats.filter(f => f !== format)
      : [...currentFormats, format];
    
    applyFilters({ ...localFilters, formats: newFormats });
  };

  // Check if any filters are active
  const hasActiveFilters = () => {
    return Object.values(localFilters).some(value => {
      if (Array.isArray(value)) return value.length > 0;
      return value !== undefined && value !== null && value !== '';
    });
  };

  if (isCollapsed) {
    return (
      <div className={`bg-white border rounded-lg p-4 ${className}`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <h3 className="font-semibold text-gray-900">Filters</h3>
            {hasActiveFilters() && (
              <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                Active
              </span>
            )}
          </div>
          <button
            onClick={onToggleCollapse}
            className="text-gray-500 hover:text-gray-700"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
            </svg>
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className={`bg-white border rounded-lg ${className}`}>
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b">
        <h3 className="font-semibold text-gray-900">Search Filters</h3>
        <div className="flex items-center gap-2">
          {hasActiveFilters() && (
            <button
              onClick={() => {
                setLocalFilters({});
                onReset();
              }}
              className="text-sm text-red-600 hover:text-red-700"
            >
              Clear All
            </button>
          )}
          {onToggleCollapse && (
            <button
              onClick={onToggleCollapse}
              className="text-gray-500 hover:text-gray-700"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" />
              </svg>
            </button>
          )}
        </div>
      </div>

      <div className="p-4 space-y-6">
        {/* Colors */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">Colors</label>
          <div className="space-y-3">
            {/* Color buttons */}
            <div className="flex gap-2">
              {colors.map(color => (
                <button
                  key={color.code}
                  onClick={() => toggleColor(color.code)}
                  className={`w-8 h-8 rounded-full border-2 flex items-center justify-center text-sm font-bold transition-all ${
                    localFilters.colors?.includes(color.code)
                      ? 'border-gray-900 shadow-lg scale-110'
                      : 'border-gray-300 hover:border-gray-400'
                  }`}
                  style={{
                    backgroundColor: color.color,
                    color: color.code === 'W' ? '#000' : '#fff'
                  }}
                  title={color.name}
                >
                  {color.code}
                </button>
              ))}
              
              {/* Colorless */}
              <button
                onClick={() => toggleColor('C')}
                className={`w-8 h-8 rounded-full border-2 flex items-center justify-center text-sm font-bold transition-all ${
                  localFilters.colors?.includes('C')
                    ? 'border-gray-900 shadow-lg scale-110'
                    : 'border-gray-300 hover:border-gray-400'
                } bg-gray-300 text-gray-700`}
                title="Colorless"
              >
                C
              </button>
            </div>

            {/* Color requirement */}
            {localFilters.colors && localFilters.colors.length > 1 && (
              <div>
                <label className="block text-xs text-gray-600 mb-1">Color Requirement</label>
                <select
                  value={localFilters.colorRequirement || 'any'}
                  onChange={(e) => applyFilters({
                    ...localFilters,
                    colorRequirement: e.target.value as 'any' | 'all' | 'exactly'
                  })}
                  className="text-sm border border-gray-300 rounded px-2 py-1"
                >
                  <option value="any">Any of these colors</option>
                  <option value="all">All of these colors</option>
                  <option value="exactly">Exactly these colors</option>
                </select>
              </div>
            )}
          </div>
        </div>

        {/* Mana Cost */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">Mana Cost</label>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs text-gray-600 mb-1">Min CMC</label>
              <input
                type="number"
                min="0"
                max="20"
                value={localFilters.minCmc || ''}
                onChange={(e) => applyFilters({
                  ...localFilters,
                  minCmc: e.target.value ? parseInt(e.target.value) : undefined
                })}
                className="w-full text-sm border border-gray-300 rounded px-2 py-1"
                placeholder="0"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-600 mb-1">Max CMC</label>
              <input
                type="number"
                min="0"
                max="20"
                value={localFilters.maxCmc || ''}
                onChange={(e) => applyFilters({
                  ...localFilters,
                  maxCmc: e.target.value ? parseInt(e.target.value) : undefined
                })}
                className="w-full text-sm border border-gray-300 rounded px-2 py-1"
                placeholder="20"
              />
            </div>
          </div>
        </div>

        {/* Card Types */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">Card Types</label>
          <div className="grid grid-cols-3 gap-2">
            {cardTypes.map(type => (
              <label key={type} className="flex items-center text-sm">
                <input
                  type="checkbox"
                  checked={localFilters.types?.includes(type) || false}
                  onChange={() => toggleType(type)}
                  className="mr-2 rounded border-gray-300"
                />
                {type}
              </label>
            ))}
          </div>
        </div>

        {/* Rarity */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">Rarity</label>
          <div className="grid grid-cols-2 gap-2">
            {rarities.map(rarity => (
              <label key={rarity} className="flex items-center text-sm">
                <input
                  type="checkbox"
                  checked={localFilters.rarity?.includes(rarity) || false}
                  onChange={() => toggleRarity(rarity)}
                  className="mr-2 rounded border-gray-300"
                />
                <span className="capitalize">{rarity}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Power/Toughness */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">Power/Toughness</label>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs text-gray-600 mb-1">Power</label>
              <input
                type="text"
                value={localFilters.power || ''}
                onChange={(e) => applyFilters({
                  ...localFilters,
                  power: e.target.value || undefined
                })}
                className="w-full text-sm border border-gray-300 rounded px-2 py-1"
                placeholder="e.g. 2, *, X"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-600 mb-1">Toughness</label>
              <input
                type="text"
                value={localFilters.toughness || ''}
                onChange={(e) => applyFilters({
                  ...localFilters,
                  toughness: e.target.value || undefined
                })}
                className="w-full text-sm border border-gray-300 rounded px-2 py-1"
                placeholder="e.g. 3, *, X"
              />
            </div>
          </div>
        </div>

        {/* Formats */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">Legal in Formats</label>
          <div className="grid grid-cols-2 gap-2">
            {formats.map(format => (
              <label key={format} className="flex items-center text-sm">
                <input
                  type="checkbox"
                  checked={localFilters.formats?.includes(format) || false}
                  onChange={() => toggleFormat(format)}
                  className="mr-2 rounded border-gray-300"
                />
                <span className="capitalize">{format.replace('_', ' ')}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Additional Text Filters */}
        <div className="space-y-3">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Artist</label>
            <input
              type="text"
              value={localFilters.artist || ''}
              onChange={(e) => applyFilters({
                ...localFilters,
                artist: e.target.value || undefined
              })}
              className="w-full text-sm border border-gray-300 rounded px-2 py-1"
              placeholder="Artist name"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Flavor Text Contains</label>
            <input
              type="text"
              value={localFilters.flavorText || ''}
              onChange={(e) => applyFilters({
                ...localFilters,
                flavorText: e.target.value || undefined
              })}
              className="w-full text-sm border border-gray-300 rounded px-2 py-1"
              placeholder="Flavor text search"
            />
          </div>
        </div>
      </div>
    </div>
  );
};

export default FilterPanel;
