'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { api, WordDraftResponse } from '@/lib/api';

export default function SubmissionFlow() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    meaning: '',
    motivation: '',
    word: '',
  });
  const [draftResult, setDraftResult] = useState<WordDraftResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const handleNext = async () => {
    if (step === 1) {
      setStep(2);
    } else if (step === 2) {
      setLoading(true);
      try {
        const result = await api.submitDraft(formData);
        setDraftResult(result);
        setStep(3);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    }
  };

  const handleFinalSubmit = async () => {
    setLoading(true);
    try {
      const result = await api.finalizeWord({ ...formData, word: formData.word });
      router.push(`/word/${result.id}`);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: '500px' }}>
      {step === 1 && (
        <div>
          <h2>Step 1: Capture Intent</h2>
          <p>What is the meaning and motivation behind this new word?</p>
          <div style={{ marginBottom: '1rem' }}>
            <label style={{ display: 'block', marginBottom: '0.5rem' }}>Meaning</label>
            <textarea
              style={{ width: '100%', padding: '0.5rem', border: '1px solid #ccc' }}
              rows={3}
              value={formData.meaning}
              onChange={(e) => setFormData({ ...formData, meaning: e.target.value })}
              placeholder="Describe the concept..."
            />
          </div>
          <div style={{ marginBottom: '1rem' }}>
            <label style={{ display: 'block', marginBottom: '0.5rem' }}>Motivation</label>
            <textarea
              style={{ width: '100%', padding: '0.5rem', border: '1px solid #ccc' }}
              rows={2}
              value={formData.motivation}
              onChange={(e) => setFormData({ ...formData, motivation: e.target.value })}
              placeholder="Why do we need this word?"
            />
          </div>
          <button className="btn" onClick={handleNext} disabled={!formData.meaning}>Next</button>
        </div>
      )}

      {step === 2 && (
        <div>
          <h2>Step 2: Name the Concept</h2>
          <p>What word would you like to coin for this?</p>
          <div style={{ marginBottom: '1rem' }}>
            <input
              style={{ width: '100%', padding: '0.5rem', border: '1px solid #ccc', fontSize: '1.25rem' }}
              type="text"
              value={formData.word}
              onChange={(e) => setFormData({ ...formData, word: e.target.value })}
              placeholder="Enter your word..."
            />
          </div>
          <button className="btn" onClick={handleNext} disabled={!formData.word || loading}>
            {loading ? 'Validating...' : 'Validate'}
          </button>
        </div>
      )}

      {step === 3 && draftResult && (
        <div>
          <h2>Step 3: Validation</h2>
          <div style={{ padding: '1rem', background: '#f9f9f9', marginBottom: '1rem' }}>
            <p><strong>Phonotactic Score:</strong> {draftResult.validity_score.toFixed(2)}</p>
            {draftResult.suggested_corrections.length > 0 && (
              <div>
                <p>Suggested corrections:</p>
                <ul>
                  {draftResult.suggested_corrections.map((c, i) => (
                    <li key={i}>{c}</li>
                  ))}
                </ul>
              </div>
            )}
            {draftResult.semantic_overlaps.length > 0 && (
              <div style={{ color: 'red' }}>
                <p>Warning: Similar words already exist!</p>
                <ul>
                  {draftResult.semantic_overlaps.map((o, i) => (
                    <li key={i}>{o}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
          <button className="btn" onClick={handleFinalSubmit} disabled={loading} style={{ marginRight: '1rem' }}>
            {loading ? 'Submitting...' : 'Coin it'}
          </button>
          <button className="btn" style={{ background: '#fff', color: '#000', border: '1px solid #000' }} onClick={() => setStep(2)}>
            Redefine
          </button>
        </div>
      )}
    </div>
  );
}
