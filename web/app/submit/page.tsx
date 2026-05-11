import Link from 'next/link';
import SubmissionFlow from '@/components/SubmissionFlow';

export default function SubmitPage() {
  return (
    <main className="container">
      <header style={{ marginBottom: '3rem' }}>
        <Link href="/" style={{ fontSize: '0.875rem', textDecoration: 'underline' }}>← Back to Feed</Link>
        <h1 style={{ fontSize: '3rem', marginTop: '1rem', marginBottom: 0 }}>Coin a word.</h1>
        <p style={{ color: '#666' }}>Follow the steps to birth a new concept into the English language.</p>
      </header>

      <SubmissionFlow />
    </main>
  );
}
