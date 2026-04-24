import { useState } from 'react';
import styles from './ScrapeForm.module.css';

export default function ScrapeForm({ onScrape, running }) {
  const [url, setUrl] = useState('');
  const [fields, setFields] = useState('');
  const [maxPages, setMaxPages] = useState(3);
  const [delay, setDelay] = useState(1);
  const [mode, setMode] = useState('ai');
  const [error, setError] = useState('');

  const handleSubmit = () => {
    setError('');
    const fieldList = fields.split('\n').map(f => f.trim()).filter(Boolean);
    if (!url.trim()) { setError('Please enter a URL.'); return; }
    if (!fieldList.length) { setError('Please enter at least one field.'); return; }
    onScrape({ url: url.trim(), fields: fieldList, maxPages, delay, mode });
  };

  return (
    <div className={styles.card}>
      <div className={styles.field}>
        <label>Website URL</label>
        <input
          type="text"
          value={url}
          onChange={e => setUrl(e.target.value)}
          placeholder="https://books.toscrape.com"
        />
      </div>

      <div className={styles.field}>
        <label>Fields to extract — one per line</label>
        <textarea
          value={fields}
          onChange={e => setFields(e.target.value)}
          placeholder={"Book title\nPrice\nStar rating\nAvailability"}
          rows={5}
        />
      </div>

      <div className={styles.row}>
        <div className={styles.field}>
          <label>Max Pages</label>
          <input
            type="number"
            value={maxPages}
            onChange={e => setMaxPages(Number(e.target.value))}
            min={1} max={20}
          />
        </div>
        <div className={styles.field}>
          <label>Delay (seconds)</label>
          <input
            type="number"
            value={delay}
            onChange={e => setDelay(Number(e.target.value))}
            min={0.5} max={5} step={0.5}
          />
        </div>
      </div>

      <div className={styles.field}>
        <label>Extraction Mode</label>
        <div className={styles.modeToggle}>
          <button
            className={`${styles.modeBtn} ${mode === 'ai' ? styles.active : ''}`}
            onClick={() => setMode('ai')}
          >
            Smart AI
          </button>
          <button
            className={`${styles.modeBtn} ${mode === 'rule' ? styles.active : ''}`}
            onClick={() => setMode('rule')}
          >
            Rule-Based
          </button>
        </div>
      </div>

      {error && <div className={styles.error}>{error}</div>}

      <button className={styles.runBtn} onClick={handleSubmit} disabled={running}>
        {running ? 'Extracting...' : 'Start Extraction'}
      </button>
    </div>
  );
}
