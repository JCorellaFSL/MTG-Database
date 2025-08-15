/**
 * SearchPage Component
 * 
 * Complete search interface combining search bar, filters, and results.
 * Handles search state management and API calls.
 */

import React, { useState, useEffect, useCallback } from 'react';
import SearchBar from './SearchBar';
import FilterPanel, { SearchFilters } from './FilterPanel';
import { CardGrid, CardDetail } from '../Card';
import { Card, cardsApi } from '../../services';

interface SearchPageProps {
  className?: string;
}

interface SearchState {
  query: string;
  filters: SearchFilters;
  results: Card[];
  loading: boolean;
  hasMore: boolean;
  page: number;
  totalResults: number;
  viewMode: 'grid' | 'list';
  selectedCard: Card | null;
  showCardDetail: boolean;
}

const SearchPage: React.FC<SearchPageProps> = ({ className = '' }) => {
  const [searchState, setSearchState] = useState<SearchState>({
    query: '',
    filters: {},
    results: [],
    loading: false,
    hasMore: false,
    page: 1,
    totalResults: 0,
    viewMode: 'grid',
    selectedCard: null,
    showCardDetail: false
  });

  const [showFilters, setShowFilters] = useState(true);
  const [filtersCollapsed, setFiltersCollapsed] = useState(false);

  // Build Scryfall query from search state
  const buildScryfallQuery = useCallback((query: string, filters: SearchFilters): string => {
    let scryfallQuery = query;
    
    // Add color filters
    if (filters.colors && filters.colors.length > 0) {
      const colorString = filters.colors.join('');
      const requirement = filters.colorRequirement || 'any';
      
      switch (requirement) {
        case 'exactly':
          scryfallQuery += ` id=${colorString}`;
          break;
        case 'all':
          scryfallQuery += ` id>=${colorString}`;
          break;
        case 'any':
        default:
          scryfallQuery += ` c:${colorString}`;
          break;
      }
    }

    // Add CMC filters
    if (filters.minCmc !== undefined) {
      scryfallQuery += ` cmc>=${filters.minCmc}`;
    }
    if (filters.maxCmc !== undefined) {
      scryfallQuery += ` cmc<=${filters.maxCmc}`;
    }

    // Add type filters
    if (filters.types && filters.types.length > 0) {
      const typeQueries = filters.types.map(type => `t:${type}`);
      scryfallQuery += ` (${typeQueries.join(' OR ')})`;
    }

    // Add rarity filters
    if (filters.rarity && filters.rarity.length > 0) {
      const rarityQueries = filters.rarity.map(rarity => `r:${rarity}`);
      scryfallQuery += ` (${rarityQueries.join(' OR ')})`;
    }

    // Add format filters
    if (filters.formats && filters.formats.length > 0) {
      const formatQueries = filters.formats.map(format => `legal:${format}`);
      scryfallQuery += ` (${formatQueries.join(' OR ')})`;
    }

    // Add power/toughness filters
    if (filters.power) {
      scryfallQuery += ` pow:${filters.power}`;
    }
    if (filters.toughness) {
      scryfallQuery += ` tou:${filters.toughness}`;
    }

    // Add artist filter
    if (filters.artist) {
      scryfallQuery += ` a:"${filters.artist}"`;
    }

    // Add flavor text filter
    if (filters.flavorText) {
      scryfallQuery += ` ft:"${filters.flavorText}"`;
    }

    return scryfallQuery.trim();
  }, []);

  // Perform search
  const performSearch = useCallback(async (
    query: string, 
    filters: SearchFilters, 
    page: number = 1, 
    append: boolean = false
  ) => {
    if (!query.trim() && Object.keys(filters).length === 0) {
      setSearchState(prev => ({
        ...prev,
        results: [],
        loading: false,
        hasMore: false,
        totalResults: 0,
        page: 1
      }));
      return;
    }

    setSearchState(prev => ({ ...prev, loading: true }));

    try {
      const scryfallQuery = buildScryfallQuery(query, filters);
      
      // Use Scryfall search endpoint
      const response = await cardsApi.get('/api/cards/scryfall/search', {
        params: {
          query: scryfallQuery || '*', // Default to all cards if no query
          page: page,
          order: 'name'
        }
      });

      const newResults = response.data || [];
      const hasMore = response.has_more || false;
      const totalCards = response.total_cards || 0;

      setSearchState(prev => ({
        ...prev,
        results: append ? [...prev.results, ...newResults] : newResults,
        loading: false,
        hasMore,
        page,
        totalResults: totalCards
      }));

    } catch (error) {
      console.error('Search failed:', error);
      setSearchState(prev => ({
        ...prev,
        results: append ? prev.results : [],
        loading: false,
        hasMore: false,
        totalResults: 0,
        page: 1
      }));
    }
  }, [buildScryfallQuery]);

  // Handle search query change
  const handleSearch = useCallback((query: string) => {
    setSearchState(prev => ({ ...prev, query, page: 1 }));
    performSearch(query, searchState.filters, 1, false);
  }, [performSearch, searchState.filters]);

  // Handle filter change
  const handleFiltersChange = useCallback((filters: SearchFilters) => {
    setSearchState(prev => ({ ...prev, filters, page: 1 }));
    performSearch(searchState.query, filters, 1, false);
  }, [performSearch, searchState.query]);

  // Handle load more
  const handleLoadMore = useCallback(() => {
    if (!searchState.loading && searchState.hasMore) {
      const nextPage = searchState.page + 1;
      performSearch(searchState.query, searchState.filters, nextPage, true);
    }
  }, [performSearch, searchState.query, searchState.filters, searchState.page, searchState.loading, searchState.hasMore]);

  // Handle card click
  const handleCardClick = (card: Card) => {
    setSearchState(prev => ({
      ...prev,
      selectedCard: card,
      showCardDetail: true
    }));
  };

  // Reset filters
  const resetFilters = () => {
    const emptyFilters = {};
    setSearchState(prev => ({ ...prev, filters: emptyFilters, page: 1 }));
    performSearch(searchState.query, emptyFilters, 1, false);
  };

  // Initial search (empty query shows recent/popular cards)
  useEffect(() => {
    performSearch('', {}, 1, false);
  }, []);

  return (
    <div className={`min-h-screen bg-gray-50 ${className}`}>
      {/* Header */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex flex-col lg:flex-row gap-4">
            {/* Search Bar */}
            <div className="flex-1">
              <SearchBar
                onSearch={handleSearch}
                placeholder="Search for Magic cards..."
                initialValue={searchState.query}
              />
            </div>

            {/* View Controls */}
            <div className="flex items-center gap-4">
              {/* View Mode Toggle */}
              <div className="flex bg-gray-100 rounded-lg p-1">
                <button
                  onClick={() => setSearchState(prev => ({ ...prev, viewMode: 'grid' }))}
                  className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
                    searchState.viewMode === 'grid'
                      ? 'bg-white text-gray-900 shadow-sm'
                      : 'text-gray-600 hover:text-gray-900'
                  }`}
                >
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M5 3a2 2 0 00-2 2v2a2 2 0 002 2h2a2 2 0 002-2V5a2 2 0 00-2-2H5zM5 11a2 2 0 00-2 2v2a2 2 0 002 2h2a2 2 0 002-2v-2a2 2 0 00-2-2H5zM11 5a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V5zM11 13a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
                  </svg>
                </button>
                <button
                  onClick={() => setSearchState(prev => ({ ...prev, viewMode: 'list' }))}
                  className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
                    searchState.viewMode === 'list'
                      ? 'bg-white text-gray-900 shadow-sm'
                      : 'text-gray-600 hover:text-gray-900'
                  }`}
                >
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M3 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd" />
                  </svg>
                </button>
              </div>

              {/* Filter Toggle */}
              <button
                onClick={() => setShowFilters(!showFilters)}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  showFilters
                    ? 'bg-blue-100 text-blue-700'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                <svg className="w-4 h-4 inline mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 100 4m0-4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 100 4m0-4v2m0-6V4" />
                </svg>
                Filters
              </button>
            </div>
          </div>

          {/* Results Summary */}
          {searchState.totalResults > 0 && (
            <div className="mt-4 text-sm text-gray-600">
              Found {searchState.totalResults.toLocaleString()} cards
              {searchState.query && (
                <span> for "{searchState.query}"</span>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="flex gap-6">
          {/* Filters Sidebar */}
          {showFilters && (
            <div className="w-80 flex-shrink-0">
              <FilterPanel
                filters={searchState.filters}
                onFiltersChange={handleFiltersChange}
                onReset={resetFilters}
                isCollapsed={filtersCollapsed}
                onToggleCollapse={() => setFiltersCollapsed(!filtersCollapsed)}
              />
            </div>
          )}

          {/* Search Results */}
          <div className="flex-1 min-w-0">
            <CardGrid
              cards={searchState.results}
              loading={searchState.loading}
              hasMore={searchState.hasMore}
              onLoadMore={handleLoadMore}
              onCardClick={handleCardClick}
              viewMode={searchState.viewMode}
              emptyMessage={
                searchState.query || Object.keys(searchState.filters).length > 0
                  ? "No cards match your search criteria"
                  : "Start searching to find cards"
              }
            />
          </div>
        </div>
      </div>

      {/* Card Detail Modal */}
      {searchState.showCardDetail && searchState.selectedCard && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="flex items-center justify-center min-h-screen px-4 pt-4 pb-20 text-center sm:block sm:p-0">
            {/* Background overlay */}
            <div
              className="fixed inset-0 transition-opacity bg-gray-500 bg-opacity-75"
              onClick={() => setSearchState(prev => ({ ...prev, showCardDetail: false }))}
            />

            {/* Modal panel */}
            <div className="inline-block w-full max-w-4xl p-6 my-8 overflow-hidden text-left align-middle transition-all transform bg-white shadow-xl rounded-2xl">
              {/* Close button */}
              <button
                onClick={() => setSearchState(prev => ({ ...prev, showCardDetail: false }))}
                className="absolute top-4 right-4 text-gray-400 hover:text-gray-600"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>

              {/* Card detail */}
              <CardDetail card={searchState.selectedCard} />
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SearchPage;
