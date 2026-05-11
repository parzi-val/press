'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { api, Word } from '@/lib/api';
import WordCard from '@/components/WordCard';

export default function Home() {
  const [words, setWords] = useState<Word[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getDiscovery()
      .then(setWords)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  return (
    <main className="container">
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '3rem' }}>
        <h1 style={{ fontSize: '3rem', margin: 0 }}>press.</h1>
        <Link href="/submit" className="btn">+ Coin Word</Link>
      </header>

      <section>
        <div style={{ display: 'flex', gap: '2rem', marginBottom: '2rem', borderBottom: '1px solid #eee' }}>
          <h2 style={{ fontSize: '1.25rem', borderBottom: '2px solid #000', paddingBottom: '0.5rem', marginBottom: '-1px' }}>Discovery</h2>
          <h2 style={{ fontSize: '1.25rem', color: '#999' }}>Trending</h2>
        </div>

        {loading ? (
          <p>Loading words...</p>
        ) : words.length === 0 ? (
          <div style={{ padding: '4rem 0', textAlign: 'center', border: '1px dashed #ccc' }}>
            <p>No words coined yet. Be the first!</p>
            <Link href="/submit" style={{ textDecoration: 'underline' }}>Start coining</Link>
          </div>
        ) : (
          <div>
            {words.map(word => (
              <WordCard key={word.id} word={word} />
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
