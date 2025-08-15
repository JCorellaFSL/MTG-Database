/**
 * CardGrid Component
 * 
 * Grid layout for displaying multiple cards with infinite scroll,
 * loading states, and responsive design.
 */

import React, { useState, useEffect, useCallback } from 'react';
import { Card } from '../../services';
import CardImage from './CardImage';
import CardPreview from './CardPreview';

interface CardGridProps {
  cards: Card[];
  loading?: boolean;
  hasMore?: boolean;
  onLoadMore?: () => void;
  onCardClick?: (card: Card) => void;
  viewMode?: 'grid' | 'list';
  className?: string;
  emptyMessage?: string;
}

const CardGrid: React.FC<CardGridProps> = ({
  cards,
  loading = false,
  hasMore = false,
  onLoadMore,
  onCardClick,
  viewMode = 'grid',
  className = '',
  emptyMessage = 'No cards found'
}) => {
  const [isLoadingMore, setIsLoadingMore] = useState(false);

  // Infinite scroll handler
  const handleScroll = useCallback(() => {
    if (!hasMore || loading || isLoadingMore || !onLoadMore) return;

    const scrollTop = document.documentElement.scrollTop;
    const scrollHeight = document.documentElement.scrollHeight;
    const clientHeight = document.documentElement.clientHeight;

    // Trigger load more when near bottom (200px threshold)
    if (scrollTop + clientHeight >= scrollHeight - 200) {
      setIsLoadingMore(true);
      onLoadMore();
    }
  }, [hasMore, loading, isLoadingMore, onLoadMore]);

  // Set up scroll listener
  useEffect(() => {
    if (onLoadMore) {
      window.addEventListener('scroll', handleScroll);
      return () => window.removeEventListener('scroll', handleScroll);
    }
  }, [handleScroll, onLoadMore]);

  // Reset loading more state when loading prop changes
  useEffect(() => {
    if (!loading) {
      setIsLoadingMore(false);
    }
  }, [loading]);

  const handleCardClick = (card: Card) => {
    if (onCardClick) {
      onCardClick(card);
    }
  };

  // Loading skeleton for grid view
  const renderGridSkeleton = () => (
    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-4">
      {Array.from({ length: 12 }).map((_, index) => (
        <div key={index} className="aspect-[2/3] bg-gray-200 rounded-lg animate-pulse">
          <div className="w-full h-full rounded-lg bg-gradient-to-br from-gray-200 to-gray-300"></div>
        </div>
      ))}
    </div>
  );

  // Loading skeleton for list view
  const renderListSkeleton = () => (
    <div className="space-y-4">
      {Array.from({ length: 6 }).map((_, index) => (
        <div key={index} className="flex gap-3 p-3 border border-gray-200 rounded-lg animate-pulse">
          <div className="w-24 h-32 bg-gray-200 rounded-lg flex-shrink-0"></div>
          <div className="flex-1 space-y-2">
            <div className="h-6 bg-gray-200 rounded w-3/4"></div>
            <div className="h-4 bg-gray-200 rounded w-1/2"></div>
            <div className="h-4 bg-gray-200 rounded w-full"></div>
            <div className="h-4 bg-gray-200 rounded w-2/3"></div>
          </div>
        </div>
      ))}
    </div>
  );

  // Empty state
  if (!loading && cards.length === 0) {
    return (
      <div className={`text-center py-12 ${className}`}>
        <div className="text-6xl mb-4">🃏</div>
        <h3 className="text-lg font-medium text-gray-900 mb-2">No Cards Found</h3>
        <p className="text-gray-500">{emptyMessage}</p>
      </div>
    );
  }

  return (
    <div className={className}>
      {/* Grid View */}
      {viewMode === 'grid' && (
        <>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-4">
            {cards.map((card) => (
              <div key={card.id} className="group">
                <CardImage
                  card={card}
                  size="normal"
                  onClick={() => handleCardClick(card)}
                  className="w-full aspect-[2/3]"
                />
                <div className="mt-2 px-1">
                  <h3 className="text-sm font-medium text-gray-900 truncate group-hover:text-blue-600 transition-colors">
                    {card.name}
                  </h3>
                  <p className="text-xs text-gray-500 truncate">
                    {card.set_name}
                  </p>
                  {card.prices?.usd && (
                    <p className="text-xs font-medium text-green-600 mt-1">
                      ${parseFloat(card.prices.usd).toFixed(2)}
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>

          {/* Loading more skeleton for grid */}
          {(loading || isLoadingMore) && (
            <div className="mt-8">
              {renderGridSkeleton()}
            </div>
          )}
        </>
      )}

      {/* List View */}
      {viewMode === 'list' && (
        <>
          <div className="space-y-4">
            {cards.map((card) => (
              <CardPreview
                key={card.id}
                card={card}
                onClick={() => handleCardClick(card)}
              />
            ))}
          </div>

          {/* Loading more skeleton for list */}
          {(loading || isLoadingMore) && (
            <div className="mt-8">
              {renderListSkeleton()}
            </div>
          )}
        </>
      )}

      {/* Load More Button (alternative to infinite scroll) */}
      {hasMore && !loading && !isLoadingMore && onLoadMore && (
        <div className="text-center mt-8">
          <button
            onClick={() => {
              setIsLoadingMore(true);
              onLoadMore();
            }}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
          >
            Load More Cards
          </button>
        </div>
      )}

      {/* Loading indicator */}
      {(loading || isLoadingMore) && cards.length > 0 && (
        <div className="text-center mt-8">
          <div className="inline-flex items-center gap-2 text-gray-600">
            <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600"></div>
            Loading more cards...
          </div>
        </div>
      )}

      {/* No more results indicator */}
      {!hasMore && cards.length > 0 && !loading && (
        <div className="text-center mt-8 text-gray-500">
          <div className="text-sm">No more cards to load</div>
        </div>
      )}
    </div>
  );
};

export default CardGrid;
