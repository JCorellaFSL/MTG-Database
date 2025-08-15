/**
 * Decks API Service
 * 
 * Handles all API calls related to deck management.
 */

import ApiService from './api';
import { Card } from './cardsApi';

// Types for deck-related API responses
export interface DeckCard {
  card_id: string;
  quantity: number;
  is_sideboard: boolean;
  card?: Card;
}

export interface Deck {
  id: string;
  name: string;
  description?: string;
  format: string;
  is_public: boolean;
  created_at: string;
  updated_at: string;
  cards?: DeckCard[];
}

export interface DecksResponse {
  decks: Deck[];
  total: number;
  skip: number;
  limit: number;
}

export interface DeckStats {
  deck_id: string;
  total_cards: number;
  sideboard_cards: number;
  mana_curve: Record<number, number>;
  color_distribution: Record<string, number>;
  format: string;
}

// Request types
export interface CreateDeckRequest {
  name: string;
  description?: string;
  format?: string;
  is_public?: boolean;
}

export interface UpdateDeckRequest {
  name?: string;
  description?: string;
  format?: string;
  is_public?: boolean;
}

export interface AddCardToDeckRequest {
  card_id: string;
  quantity?: number;
  is_sideboard?: boolean;
}

// Query parameters
export interface DeckSearchParams {
  skip?: number;
  limit?: number;
  format?: string;
  search?: string;
  public_only?: boolean;
}

class DecksApiService extends ApiService {
  private readonly basePath = '/api/decks';

  /**
   * Get decks with optional filtering and pagination
   */
  async getDecks(params: DeckSearchParams = {}): Promise<DecksResponse> {
    const queryParams = new URLSearchParams();
    
    if (params.skip !== undefined) queryParams.append('skip', params.skip.toString());
    if (params.limit !== undefined) queryParams.append('limit', params.limit.toString());
    if (params.format) queryParams.append('format', params.format);
    if (params.search) queryParams.append('search', params.search);
    if (params.public_only !== undefined) queryParams.append('public_only', params.public_only.toString());

    const url = `${this.basePath}?${queryParams.toString()}`;
    return this.get<DecksResponse>(url);
  }

  /**
   * Create a new deck
   */
  async createDeck(deckData: CreateDeckRequest): Promise<Deck> {
    return this.post<Deck>(this.basePath, deckData);
  }

  /**
   * Get a specific deck by ID
   */
  async getDeck(deckId: string): Promise<Deck> {
    return this.get<Deck>(`${this.basePath}/${deckId}`);
  }

  /**
   * Update a deck
   */
  async updateDeck(deckId: string, deckData: UpdateDeckRequest): Promise<Deck> {
    return this.put<Deck>(`${this.basePath}/${deckId}`, deckData);
  }

  /**
   * Delete a deck
   */
  async deleteDeck(deckId: string): Promise<{ message: string; deck_id: string }> {
    return this.delete(`${this.basePath}/${deckId}`);
  }

  /**
   * Add a card to a deck
   */
  async addCardToDeck(deckId: string, cardData: AddCardToDeckRequest): Promise<{ message: string; deck_id: string; card_id: string }> {
    return this.post(`${this.basePath}/${deckId}/cards`, cardData);
  }

  /**
   * Remove a card from a deck
   */
  async removeCardFromDeck(
    deckId: string, 
    cardId: string, 
    options: {
      is_sideboard?: boolean;
      quantity?: number;
    } = {}
  ): Promise<{ message: string; deck_id: string; card_id: string }> {
    const queryParams = new URLSearchParams();
    
    if (options.is_sideboard !== undefined) {
      queryParams.append('is_sideboard', options.is_sideboard.toString());
    }
    if (options.quantity !== undefined) {
      queryParams.append('quantity', options.quantity.toString());
    }

    const url = `${this.basePath}/${deckId}/cards/${cardId}?${queryParams.toString()}`;
    return this.delete(url);
  }

  /**
   * Get deck statistics
   */
  async getDeckStats(deckId: string): Promise<DeckStats> {
    return this.get<DeckStats>(`${this.basePath}/${deckId}/stats`);
  }

  /**
   * Get public decks (convenience method)
   */
  async getPublicDecks(params: Omit<DeckSearchParams, 'public_only'> = {}): Promise<DecksResponse> {
    return this.getDecks({ ...params, public_only: true });
  }

  /**
   * Search decks by name
   */
  async searchDecks(query: string, params: Omit<DeckSearchParams, 'search'> = {}): Promise<DecksResponse> {
    return this.getDecks({ ...params, search: query });
  }

  /**
   * Get decks by format
   */
  async getDecksByFormat(format: string, params: Omit<DeckSearchParams, 'format'> = {}): Promise<DecksResponse> {
    return this.getDecks({ ...params, format });
  }

  /**
   * Duplicate a deck (create a copy)
   */
  async duplicateDeck(deckId: string, newName: string): Promise<Deck> {
    // Get the original deck
    const originalDeck = await this.getDeck(deckId);
    
    // Create a new deck with the same properties
    const newDeck = await this.createDeck({
      name: newName,
      description: `Copy of ${originalDeck.name}`,
      format: originalDeck.format,
      is_public: false // Always create private copies
    });

    // Add all cards from the original deck
    if (originalDeck.cards) {
      for (const deckCard of originalDeck.cards) {
        await this.addCardToDeck(newDeck.id, {
          card_id: deckCard.card_id,
          quantity: deckCard.quantity,
          is_sideboard: deckCard.is_sideboard
        });
      }
    }

    // Return the complete deck with cards
    return this.getDeck(newDeck.id);
  }
}

// Export singleton instance
const decksApi = new DecksApiService();
export default decksApi;
