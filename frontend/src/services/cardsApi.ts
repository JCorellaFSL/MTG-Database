/**
 * Cards API Service
 * 
 * Handles all API calls related to MTG cards.
 */

import ApiService from './api';

// Types for card-related API responses
export interface Card {
  id: string;
  name: string;
  mana_cost?: string;
  cmc?: number;
  type_line: string;
  oracle_text?: string;
  power?: string;
  toughness?: string;
  colors?: string[];
  color_identity?: string[];
  rarity: string;
  set_code: string;
  collector_number: string;
  image_uris?: {
    small?: string;
    normal?: string;
    large?: string;
    art_crop?: string;
    border_crop?: string;
  };
  prices?: {
    usd?: string;
    usd_foil?: string;
    eur?: string;
    tix?: string;
  };
  legalities?: Record<string, string>;
  released_at?: string;
  scryfall_uri?: string;
}

export interface CardsResponse {
  cards: Card[];
  total: number;
  skip: number;
  limit: number;
}

export interface CardSearchResponse {
  cards: Card[];
  query: string;
  exact: boolean;
  results: number;
}

export interface RandomCardsResponse {
  cards: Card[];
  count: number;
}

// Query parameters for card searches
export interface CardSearchParams {
  skip?: number;
  limit?: number;
  search?: string;
  colors?: string;
  mana_cost?: number;
  card_type?: string;
}

export interface CardNameSearchParams {
  exact?: boolean;
  limit?: number;
}

class CardsApiService extends ApiService {
  private readonly basePath = '/api/cards';

  /**
   * Get cards with optional filtering and pagination
   */
  async getCards(params: CardSearchParams = {}): Promise<CardsResponse> {
    const queryParams = new URLSearchParams();
    
    if (params.skip !== undefined) queryParams.append('skip', params.skip.toString());
    if (params.limit !== undefined) queryParams.append('limit', params.limit.toString());
    if (params.search) queryParams.append('search', params.search);
    if (params.colors) queryParams.append('colors', params.colors);
    if (params.mana_cost !== undefined) queryParams.append('mana_cost', params.mana_cost.toString());
    if (params.card_type) queryParams.append('card_type', params.card_type);

    const url = `${this.basePath}?${queryParams.toString()}`;
    return this.get<CardsResponse>(url);
  }

  /**
   * Get a specific card by ID
   */
  async getCard(cardId: string): Promise<Card> {
    return this.get<Card>(`${this.basePath}/${cardId}`);
  }

  /**
   * Search for cards by name
   */
  async searchCardsByName(name: string, params: CardNameSearchParams = {}): Promise<CardSearchResponse> {
    const queryParams = new URLSearchParams();
    
    if (params.exact !== undefined) queryParams.append('exact', params.exact.toString());
    if (params.limit !== undefined) queryParams.append('limit', params.limit.toString());

    const url = `${this.basePath}/search/${encodeURIComponent(name)}?${queryParams.toString()}`;
    return this.get<CardSearchResponse>(url);
  }

  /**
   * Get random cards
   */
  async getRandomCards(count: number = 1): Promise<RandomCardsResponse> {
    if (count < 1 || count > 50) {
      throw new Error('Count must be between 1 and 50');
    }
    return this.get<RandomCardsResponse>(`${this.basePath}/random/${count}`);
  }

  /**
   * Search cards with advanced filters
   */
  async advancedSearch(filters: {
    name?: string;
    colors?: string[];
    types?: string[];
    minCmc?: number;
    maxCmc?: number;
    rarity?: string[];
    sets?: string[];
    formats?: string[];
  }): Promise<CardsResponse> {
    const params: CardSearchParams = {};
    
    if (filters.name) {
      params.search = filters.name;
    }
    
    if (filters.colors && filters.colors.length > 0) {
      params.colors = filters.colors.join('');
    }
    
    if (filters.types && filters.types.length > 0) {
      params.card_type = filters.types.join(' ');
    }
    
    // For min/max CMC, we'll use the single mana_cost param for now
    // This could be enhanced in the backend to support ranges
    if (filters.minCmc !== undefined) {
      params.mana_cost = filters.minCmc;
    }

    return this.getCards(params);
  }
}

// Export singleton instance
const cardsApi = new CardsApiService();
export default cardsApi;
