const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface Word {
  id: string;
  word: string;
  meaning: string;
  motivation: string;
  validity_score: number;
  status: 'draft' | 'published' | 'rejected';
  anonymous: boolean;
  created_at: string;
}

export interface WordDraftResponse {
  word: string;
  meaning: string;
  motivation: string;
  validity_score: number;
  suggested_corrections: string[];
  semantic_overlaps: string[];
}

export interface AdoptionData {
  word_id: string;
  source: string;
  count: number;
  recorded_at: string;
}

export const api = {
  async getDiscovery(): Promise<Word[]> {
    const res = await fetch(`${API_URL}/discovery/`);
    if (!res.ok) throw new Error('Failed to fetch discovery');
    return res.json();
  },

  async getTrending(): Promise<Word[]> {
    const res = await fetch(`${API_URL}/discovery/trending`);
    if (!res.ok) throw new Error('Failed to fetch trending');
    return res.json();
  },

  async submitDraft(data: { word?: string; meaning: string; motivation: string }): Promise<WordDraftResponse> {
    const res = await fetch(`${API_URL}/words/draft`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to submit draft');
    return res.json();
  },

  async finalizeWord(data: { word: string; meaning: string; motivation: string; proceed_with_warnings?: boolean }): Promise<Word> {
    const res = await fetch(`${API_URL}/words/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to finalize word');
    return res.json();
  },

  async getWord(id: string): Promise<Word> {
    const res = await fetch(`${API_URL}/words/${id}`);
    if (!res.ok) throw new Error('Failed to fetch word');
    return res.json();
  },

  async getAdoption(id: string): Promise<AdoptionData[]> {
    const res = await fetch(`${API_URL}/adoption/${id}`);
    if (!res.ok) throw new Error('Failed to fetch adoption data');
    return res.json();
  }
};
