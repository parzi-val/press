interface Props {
  overlaps: string[];
  onRedefine: () => void;
  onProceed: () => void;
}

export default function SemanticWarning({ overlaps, onRedefine, onProceed }: Props) {
  if (overlaps.length === 0) return null;

  return (
    <div style={{ padding: '1rem', border: '1px solid #000', margin: '1rem 0', background: '#fff' }}>
      <h3 style={{ color: '#000', marginTop: 0 }}>⚠️ Semantic Overlap Detected</h3>
      <p>These existing words have similar descriptions:</p>
      <ul style={{ paddingLeft: '1.5rem' }}>
        {overlaps.map((word, i) => (
          <li key={i}><strong>{word}</strong></li>
        ))}
      </ul>
      <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem' }}>
        <button className="btn" onClick={onProceed} style={{ background: '#eee', color: '#000' }}>Proceed anyway</button>
        <button className="btn" onClick={onRedefine}>Redefine meaning</button>
      </div>
    </div>
  );
}
