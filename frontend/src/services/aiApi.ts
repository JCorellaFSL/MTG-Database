/**
 * AI API Service
 * 
 * Handles all API calls related to AI-powered features.
 */

import ApiService from './api';

// Types for AI-related API responses
export interface AiStatus {
  ai_available: boolean;
  openai_configured: boolean;
  anthropic_configured: boolean;
  features: string[];
}

export interface DeckAnalysisRequest {
  deck_id: string;
  analysis_type?: 'general' | 'competitive' | 'casual' | 'budget';
}

export interface DeckAnalysisResponse {
  deck_id: string;
  analysis_type: string;
  status: string;
  message: string;
  suggestions: string[];
  score: {
    overall: string;
    consistency: string;
    power_level: string;
    mana_curve: string;
  };
}

export interface CardRecommendationRequest {
  deck_id?: string;
  colors?: string[];
  format?: string;
  budget?: number;
  strategy?: string;
}

export interface CardRecommendation {
  card_name: string;
  reason: string;
  synergy_score: number;
  price_estimate: number;
}

export interface CardRecommendationResponse {
  recommendations: CardRecommendation[];
  criteria: {
    colors?: string[];
    format?: string;
    budget?: number;
    strategy?: string;
  };
  status: string;
  message: string;
}

export interface StrategyRequest {
  deck_id: string;
  opponent_deck_type?: string;
  format?: string;
}

export interface StrategyAdvice {
  general: string[];
  mulligan: string;
  early_game: string;
  mid_game: string;
  late_game: string;
  sideboard: string;
}

export interface StrategyResponse {
  deck_id: string;
  opponent_deck_type?: string;
  format: string;
  advice: StrategyAdvice;
  status: string;
  message: string;
}

export interface MetaArchetype {
  name: string;
  meta_share: number;
  win_rate: number;
  trend: 'rising' | 'falling' | 'stable';
}

export interface TrendingCard {
  name: string;
  adoption_rate: number;
  price_trend: 'rising' | 'falling' | 'stable';
}

export interface MetaInsights {
  format: string;
  timeframe: string;
  top_archetypes: MetaArchetype[];
  trending_cards: TrendingCard[];
  meta_shifts: string[];
  status: string;
  message: string;
}

class AiApiService extends ApiService {
  private readonly basePath = '/api/ai';

  /**
   * Check AI service status and availability
   */
  async getStatus(): Promise<AiStatus> {
    return this.get<AiStatus>(this.basePath);
  }

  /**
   * Analyze a deck using AI
   */
  async analyzeDeck(request: DeckAnalysisRequest): Promise<DeckAnalysisResponse> {
    return this.post<DeckAnalysisResponse>(`${this.basePath}/analyze-deck`, request);
  }

  /**
   * Get AI-powered card recommendations
   */
  async getCardRecommendations(request: CardRecommendationRequest): Promise<CardRecommendationResponse> {
    return this.post<CardRecommendationResponse>(`${this.basePath}/recommend-cards`, request);
  }

  /**
   * Get AI-powered strategy advice
   */
  async getStrategyAdvice(request: StrategyRequest): Promise<StrategyResponse> {
    return this.post<StrategyResponse>(`${this.basePath}/strategy-advice`, request);
  }

  /**
   * Get meta game insights
   */
  async getMetaInsights(
    format: string = 'Standard',
    timeframe: string = 'current'
  ): Promise<MetaInsights> {
    const queryParams = new URLSearchParams({
      format,
      timeframe
    });

    return this.get<MetaInsights>(`${this.basePath}/meta-insights?${queryParams.toString()}`);
  }

  /**
   * Get recommendations for a specific deck
   */
  async getDeckRecommendations(deckId: string, strategy?: string): Promise<CardRecommendationResponse> {
    return this.getCardRecommendations({
      deck_id: deckId,
      strategy
    });
  }

  /**
   * Get budget-friendly recommendations
   */
  async getBudgetRecommendations(
    colors: string[],
    budget: number,
    format: string = 'Standard'
  ): Promise<CardRecommendationResponse> {
    return this.getCardRecommendations({
      colors,
      budget,
      format,
      strategy: 'budget'
    });
  }

  /**
   * Get competitive analysis for a deck
   */
  async getCompetitiveAnalysis(deckId: string): Promise<DeckAnalysisResponse> {
    return this.analyzeDeck({
      deck_id: deckId,
      analysis_type: 'competitive'
    });
  }

  /**
   * Get casual deck suggestions
   */
  async getCasualAnalysis(deckId: string): Promise<DeckAnalysisResponse> {
    return this.analyzeDeck({
      deck_id: deckId,
      analysis_type: 'casual'
    });
  }

  /**
   * Get sideboard advice for a deck
   */
  async getSideboardAdvice(
    deckId: string,
    opponentDeckType?: string,
    format: string = 'Standard'
  ): Promise<StrategyResponse> {
    return this.getStrategyAdvice({
      deck_id: deckId,
      opponent_deck_type: opponentDeckType,
      format
    });
  }

  /**
   * Check if AI features are available
   */
  async isAiAvailable(): Promise<boolean> {
    try {
      const status = await this.getStatus();
      return status.ai_available;
    } catch (error) {
      console.warn('Failed to check AI availability:', error);
      return false;
    }
  }

  /**
   * Get available AI features
   */
  async getAvailableFeatures(): Promise<string[]> {
    try {
      const status = await this.getStatus();
      return status.features;
    } catch (error) {
      console.warn('Failed to get AI features:', error);
      return [];
    }
  }
}

// Export singleton instance
const aiApi = new AiApiService();
export default aiApi;
