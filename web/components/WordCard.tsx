import Link from 'next/link';
import { Word } from '@/lib/api';

export default function WordCard({ word }: { word: Word }) {
  return (
    <div className="card">
      <Link href={`/word/${word.id}`}>
        <h3 style={{ margin: '0 0 0.5rem 0', fontSize: '1.5rem' }}>{word.word}</h3>
      </Link>
      <p style={{ margin: '0 0 1rem 0', color: '#666' }}>{word.meaning}</p>
      <div style={{ display: 'flex', gap: '1rem', fontSize: '0.875rem' }}>
        <span>Score: {word.validity_score.toFixed(2)}</span>
        <span>{new Date(word.created_at).toLocaleDateString()}</span>
      </div>
    </div>
  );
}
