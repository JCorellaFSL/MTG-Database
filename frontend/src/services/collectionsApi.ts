/**
 * Collections API Service
 * 
 * Handles all API calls related to collection management.
 */

import ApiService from './api';
import { Card } from './cardsApi';

// Enums
export enum CardCondition {
  MINT = 'mint',
  NEAR_MINT = 'near_mint',
  LIGHTLY_PLAYED = 'lightly_played',
  MODERATELY_PLAYED = 'moderately_played',
  HEAVILY_PLAYED = 'heavily_played',
  DAMAGED = 'damaged'
}

export enum CardLanguage {
  EN = 'en',
  ES = 'es',
  FR = 'fr',
  DE = 'de',
  IT = 'it',
  PT = 'pt',
  JA = 'ja',
  KO = 'ko',
  RU = 'ru',
  ZHS = 'zhs',
  ZHT = 'zht'
}

// Types for collection-related API responses
export interface CollectionCard {
  card_id: string;
  quantity: number;
  condition: CardCondition;
  language: CardLanguage;
  foil: boolean;
  price_paid?: number;
  notes?: string;
  card?: Card;
}

export interface Collection {
  id: string;
  name: string;
  description?: string;
  is_public: boolean;
  created_at: string;
  updated_at: string;
  cards?: CollectionCard[];
}

export interface CollectionsResponse {
  collections: Collection[];
  total: number;
  skip: number;
  limit: number;
}

export interface CollectionStats {
  collection_id: string;
  total_cards: number;
  total_value: number;
  condition_distribution: Record<string, number>;
  color_distribution: Record<string, number>;
  rarity_distribution: Record<string, number>;
  foil_count: number;
  unique_cards: number;
}

// Request types
export interface CreateCollectionRequest {
  name: string;
  description?: string;
  is_public?: boolean;
}

export interface AddCardToCollectionRequest {
  card_id: string;
  quantity?: number;
  condition?: CardCondition;
  language?: CardLanguage;
  foil?: boolean;
  price_paid?: number;
  notes?: string;
}

export interface UpdateCollectionCardRequest {
  quantity?: number;
  condition?: CardCondition;
  language?: CardLanguage;
  foil?: boolean;
  price_paid?: number;
  notes?: string;
}

// Query parameters
export interface CollectionSearchParams {
  skip?: number;
  limit?: number;
  search?: string;
  public_only?: boolean;
}

class CollectionsApiService extends ApiService {
  private readonly basePath = '/api/collection';

  /**
   * Get collections with optional filtering and pagination
   */
  async getCollections(params: CollectionSearchParams = {}): Promise<CollectionsResponse> {
    const queryParams = new URLSearchParams();
    
    if (params.skip !== undefined) queryParams.append('skip', params.skip.toString());
    if (params.limit !== undefined) queryParams.append('limit', params.limit.toString());
    if (params.search) queryParams.append('search', params.search);
    if (params.public_only !== undefined) queryParams.append('public_only', params.public_only.toString());

    const url = `${this.basePath}?${queryParams.toString()}`;
    return this.get<CollectionsResponse>(url);
  }

  /**
   * Create a new collection
   */
  async createCollection(collectionData: CreateCollectionRequest): Promise<Collection> {
    return this.post<Collection>(this.basePath, collectionData);
  }

  /**
   * Get a specific collection by ID
   */
  async getCollection(collectionId: string): Promise<Collection> {
    return this.get<Collection>(`${this.basePath}/${collectionId}`);
  }

  /**
   * Delete a collection
   */
  async deleteCollection(collectionId: string): Promise<{ message: string; collection_id: string }> {
    return this.delete(`${this.basePath}/${collectionId}`);
  }

  /**
   * Add a card to a collection
   */
  async addCardToCollection(
    collectionId: string, 
    cardData: AddCardToCollectionRequest
  ): Promise<{ message: string; collection_id: string; card_id: string }> {
    return this.post(`${this.basePath}/${collectionId}/cards`, cardData);
  }

  /**
   * Update a card in a collection
   */
  async updateCollectionCard(
    collectionId: string,
    cardId: string,
    cardData: UpdateCollectionCardRequest,
    options: {
      condition?: CardCondition;
      language?: CardLanguage;
      foil?: boolean;
    } = {}
  ): Promise<{ message: string; collection_id: string; card_id: string }> {
    const queryParams = new URLSearchParams();
    
    if (options.condition) queryParams.append('condition', options.condition);
    if (options.language) queryParams.append('language', options.language);
    if (options.foil !== undefined) queryParams.append('foil', options.foil.toString());

    const url = `${this.basePath}/${collectionId}/cards/${cardId}?${queryParams.toString()}`;
    return this.put(url, cardData);
  }

  /**
   * Remove a card from a collection
   */
  async removeCardFromCollection(
    collectionId: string,
    cardId: string,
    options: {
      condition?: CardCondition;
      language?: CardLanguage;
      foil?: boolean;
      quantity?: number;
    } = {}
  ): Promise<{ message: string; collection_id: string; card_id: string }> {
    const queryParams = new URLSearchParams();
    
    if (options.condition) queryParams.append('condition', options.condition);
    if (options.language) queryParams.append('language', options.language);
    if (options.foil !== undefined) queryParams.append('foil', options.foil.toString());
    if (options.quantity !== undefined) queryParams.append('quantity', options.quantity.toString());

    const url = `${this.basePath}/${collectionId}/cards/${cardId}?${queryParams.toString()}`;
    return this.delete(url);
  }

  /**
   * Get collection statistics
   */
  async getCollectionStats(collectionId: string): Promise<CollectionStats> {
    return this.get<CollectionStats>(`${this.basePath}/${collectionId}/stats`);
  }

  /**
   * Get public collections (convenience method)
   */
  async getPublicCollections(params: Omit<CollectionSearchParams, 'public_only'> = {}): Promise<CollectionsResponse> {
    return this.getCollections({ ...params, public_only: true });
  }

  /**
   * Search collections by name
   */
  async searchCollections(query: string, params: Omit<CollectionSearchParams, 'search'> = {}): Promise<CollectionsResponse> {
    return this.getCollections({ ...params, search: query });
  }

  /**
   * Add multiple cards to a collection (batch operation)
   */
  async addMultipleCards(
    collectionId: string,
    cards: AddCardToCollectionRequest[]
  ): Promise<{ success: number; failed: number; errors: string[] }> {
    const results = {
      success: 0,
      failed: 0,
      errors: [] as string[]
    };

    for (const card of cards) {
      try {
        await this.addCardToCollection(collectionId, card);
        results.success++;
      } catch (error) {
        results.failed++;
        results.errors.push(`Failed to add card ${card.card_id}: ${error}`);
      }
    }

    return results;
  }

  /**
   * Get collection value breakdown
   */
  async getCollectionValue(collectionId: string): Promise<{
    total_value: number;
    value_by_condition: Record<string, number>;
    value_by_rarity: Record<string, number>;
    most_valuable_cards: Array<{
      card_id: string;
      name: string;
      value: number;
      quantity: number;
    }>;
  }> {
    const stats = await this.getCollectionStats(collectionId);
    const collection = await this.getCollection(collectionId);
    
    // Calculate value breakdowns
    const valueByCondition: Record<string, number> = {};
    const valueByRarity: Record<string, number> = {};
    const cardValues: Array<{
      card_id: string;
      name: string;
      value: number;
      quantity: number;
    }> = [];

    if (collection.cards) {
      for (const collectionCard of collection.cards) {
        const cardValue = (collectionCard.price_paid || 0) * collectionCard.quantity;
        
        // Group by condition
        const condition = collectionCard.condition;
        valueByCondition[condition] = (valueByCondition[condition] || 0) + cardValue;
        
        // Group by rarity (if card data available)
        if (collectionCard.card) {
          const rarity = collectionCard.card.rarity;
          valueByRarity[rarity] = (valueByRarity[rarity] || 0) + cardValue;
          
          // Track individual card values
          cardValues.push({
            card_id: collectionCard.card_id,
            name: collectionCard.card.name,
            value: cardValue,
            quantity: collectionCard.quantity
          });
        }
      }
    }

    // Sort cards by value and take top 10
    const mostValuableCards = cardValues
      .sort((a, b) => b.value - a.value)
      .slice(0, 10);

    return {
      total_value: stats.total_value,
      value_by_condition: valueByCondition,
      value_by_rarity: valueByRarity,
      most_valuable_cards: mostValuableCards
    };
  }
}

// Export singleton instance
const collectionsApi = new CollectionsApiService();
export default collectionsApi;
