/**
 * API Services Index
 * 
 * Central export point for all API services.
 */

// Export all API services
export { default as ApiService, apiClient } from './api';
export { default as cardsApi } from './cardsApi';
export { default as decksApi } from './decksApi';
export { default as collectionsApi } from './collectionsApi';
export { default as aiApi } from './aiApi';

// Export types
export type { Card, CardsResponse, CardSearchResponse, RandomCardsResponse, CardSearchParams, CardNameSearchParams } from './cardsApi';
export type { 
  Deck, 
  DeckCard, 
  DecksResponse, 
  DeckStats, 
  CreateDeckRequest, 
  UpdateDeckRequest, 
  AddCardToDeckRequest, 
  DeckSearchParams 
} from './decksApi';
export type { 
  Collection, 
  CollectionCard, 
  CollectionsResponse, 
  CollectionStats, 
  CreateCollectionRequest, 
  AddCardToCollectionRequest, 
  UpdateCollectionCardRequest, 
  CollectionSearchParams,
  CardCondition,
  CardLanguage
} from './collectionsApi';
export type { 
  AiStatus, 
  DeckAnalysisRequest, 
  DeckAnalysisResponse, 
  CardRecommendationRequest, 
  CardRecommendationResponse, 
  StrategyRequest, 
  StrategyResponse, 
  MetaInsights,
  MetaArchetype,
  TrendingCard
} from './aiApi';

// Export API response types
export interface ApiResponse<T = any> {
  data: T;
  message?: string;
  status: number;
}

export interface ApiError {
  detail: string;
  status_code: number;
}
