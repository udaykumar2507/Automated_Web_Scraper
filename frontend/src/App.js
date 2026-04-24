import { useState } from 'react';
import ScrapeForm from './components/ScrapeForm';
import LogPanel from './components/LogPanel';
import ResultsPanel from './components/ResultsPanel';
import RagPanel from './components/RagPanel';
import styles from './App.module.css';

export default function App() {
  const [logs, setLogs] = useState([]);
  const [progress, setProgress] = useState(0);
  const [running, setRunning] = useState(false);
  const [records, setRecords] = useState([]);
  const [ragStored, setRagStored] = useState(0);
  const [pagesScraped, setPagesScraped] = useState(0);
  const [showResults, setShowResults] = useState(false);

  const addLog = (msg, type = '') => {
    const time = new Date().toLocaleTimeString();
    setLogs(prev => [...prev, { msg, type, time }]);
  };

  const handleScrape = async ({ url, fields, maxPages, delay, mode }) => {
    setRunning(true);
    setLogs([]);
    setProgress(0);
    setShowResults(false);
    setRecords([]);

    addLog(`URL: ${url}`, 'inf');
    addLog(`Fields: ${fields.join(', ')}`, 'inf');
    addLog('Sending to backend...');
    setProgress(15);

    try {
      const res = await fetch('/scrape', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url, fields, max_pages: maxPages, delay, mode, save_rag: true })
      });

      setProgress(80);
      const data = await res.json();
      if (!res.ok || data.error) throw new Error(data.error || 'Server error');

      setProgress(100);
      addLog(`Pages scraped: ${data.pages_scraped}`, 'ok');
      addLog(`Records found: ${data.total}`, 'ok');
      addLog(`Stored in RAG: ${data.stored_in_rag} records`, 'ok');
      addLog('Done.', 'ok');

      setRecords(data.records);
      setRagStored(data.stored_in_rag);
      setPagesScraped(data.pages_scraped);
      setShowResults(true);

    } catch (err) {
      addLog(`Error: ${err.message}`, 'err');
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <h1 className={styles.title}>AI Web Scraper</h1>
        <p className={styles.subtitle}>Groq · Llama 3.3 70B · ChromaDB RAG</p>
      </header>

      <ScrapeForm onScrape={handleScrape} running={running} />

      {logs.length > 0 && (
        <LogPanel logs={logs} progress={progress} />
      )}

      {showResults && (
        <>
          <ResultsPanel
            records={records}
            pagesScraped={pagesScraped}
            ragStored={ragStored}
          />
          <RagPanel />
        </>
      )}
    </div>
  );
}
