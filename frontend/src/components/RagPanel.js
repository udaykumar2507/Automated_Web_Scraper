import { useState } from 'react';
import styles from './RagPanel.module.css';

export default function RagPanel() {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState(null);
  const [meta, setMeta] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const askQuestion = async () => {
    setError('');
    setAnswer(null);
    setMeta(null);

    if (!question.trim()) {
      setError('Please enter a question.');
      return;
    }

    setLoading(true);

    try {
      const res = await fetch('/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
      });

      const data = await res.json();
      if (!res.ok || data.error) throw new Error(data.error);

      setAnswer(data.answer);
      setMeta({
        contextUsed: data.context_used,
        sources: data.sources
      });

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleKey = (e) => {
    if (e.key === 'Enter') askQuestion();
  };

  return (
    <div className={styles.card}>
      <div className={styles.topRow}>
        <div className={styles.label}>Ask your scraped data</div>
        <span className={styles.badge}>RAG</span>
      </div>

      <div className={styles.inputRow}>
        <input
          type="text"
          value={question}
          onChange={e => setQuestion(e.target.value)}
          onKeyDown={handleKey}
          placeholder="What is the cheapest book? Which item has the highest rating?"
          className={styles.input}
        />
        <button
          className={styles.askBtn}
          onClick={askQuestion}
          disabled={loading}
        >
          {loading ? '...' : 'Ask'}
        </button>
      </div>

      {error && (
        <div className={styles.error}>{error}</div>
      )}

      {answer && (
        <div className={styles.answerBox}>
          <div className={styles.answerText}>{answer}</div>
          {meta && (
            <div className={styles.answerMeta}>
              Context: {meta.contextUsed} records &nbsp;·&nbsp; Source: {meta.sources.join(', ')}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
