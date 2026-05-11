'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { api, Word, AdoptionData } from '@/lib/api';
import AdoptionChart from '@/components/AdoptionChart';

export default function WordPage({ params }: { params: { id: string } }) {
  const [word, setWord] = useState<Word | null>(null);
  const [adoption, setAdoption] = useState<AdoptionData[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.getWord(params.id),
      api.getAdoption(params.id)
    ]).then(([w, a]) => {
      setWord(w);
      setAdoption(a);
    }).catch(console.error)
    .finally(() => setLoading(false));
  }, [params.id]);

  if (loading) return <div className="container">Loading...</div>;
  if (!word) return <div className="container">Word not found.</div>;

  return (
    <main className="container">
      <header style={{ marginBottom: '3rem' }}>
        <Link href="/" style={{ fontSize: '0.875rem', textDecoration: 'underline' }}>← Back to Feed</Link>
        <h1 style={{ fontSize: '4rem', marginTop: '1rem', marginBottom: '0.5rem' }}>{word.word}</h1>
        <div style={{ display: 'flex', gap: '1rem', color: '#666' }}>
          <span>Validity Score: {word.validity_score.toFixed(2)}</span>
          <span>Coined on {new Date(word.created_at).toLocaleDateString()}</span>
        </div>
      </header>

      <section style={{ marginBottom: '3rem' }}>
        <h2 style={{ fontSize: '1.25rem', textTransform: 'uppercase', color: '#999', letterSpacing: '0.1em' }}>Definition</h2>
        <p style={{ fontSize: '1.5rem', lineHeight: '1.4' }}>{word.meaning}</p>
      </section>

      <section style={{ marginBottom: '3rem' }}>
        <h2 style={{ fontSize: '1.25rem', textTransform: 'uppercase', color: '#999', letterSpacing: '0.1em' }}>Motivation</h2>
        <p style={{ fontSize: '1.125rem', color: '#333' }}>{word.motivation}</p>
      </section>

      <section>
        <AdoptionChart data={adoption} />
      </section>
    </main>
  );
}
