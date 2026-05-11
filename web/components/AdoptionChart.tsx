import { AdoptionData } from '@/lib/api';

export default function AdoptionChart({ data }: { data: AdoptionData[] }) {
  if (!data || data.length === 0) return <p>No adoption data yet.</p>;

  // Simple mock chart using div bars
  const maxCount = Math.max(...data.map(d => d.count));

  return (
    <div style={{ padding: '1rem', border: '1px solid #eee' }}>
      <h3 style={{ marginTop: 0 }}>Adoption Over Time</h3>
      <div style={{ display: 'flex', alignItems: 'flex-end', height: '150px', gap: '10px' }}>
        {data.map((d, i) => (
          <div key={i} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <div 
              style={{ 
                width: '100%', 
                background: '#000', 
                height: `${(d.count / maxCount) * 100}%`,
                transition: 'height 0.5s ease-out'
              }} 
            />
            <span style={{ fontSize: '10px', marginTop: '5px' }}>{d.source}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
