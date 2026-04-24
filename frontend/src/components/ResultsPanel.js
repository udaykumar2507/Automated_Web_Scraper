import styles from './ResultsPanel.module.css';

export default function ResultsPanel({ records, pagesScraped, ragStored }) {
  if (!records.length) return null;

  const keys = Object.keys(records[0]).filter(k => k !== '_source_page');

  const downloadCSV = () => {
    const csv = [
      keys.join(','),
      ...records.map(r =>
        keys.map(k => `"${(r[k] ?? '').toString().replace(/"/g, '""')}"`).join(',')
      )
    ].join('\n');
    trigger(csv, 'scraped_data.csv', 'text/csv');
  };

  const downloadJSON = () => {
    trigger(JSON.stringify(records, null, 2), 'scraped_data.json', 'application/json');
  };

  const trigger = (content, name, type) => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([content], { type }));
    a.download = name;
    a.click();
  };

  return (
    <div className={styles.card}>
      <div className={styles.label}>Results</div>

      <div className={styles.metrics}>
        <div className={styles.metric}>
          <div className={styles.metricVal}>{records.length}</div>
          <div className={styles.metricLabel}>Records</div>
        </div>
        <div className={styles.metric}>
          <div className={styles.metricVal}>{keys.length}</div>
          <div className={styles.metricLabel}>Fields</div>
        </div>
        <div className={styles.metric}>
          <div className={styles.metricVal}>{pagesScraped}</div>
          <div className={styles.metricLabel}>Pages</div>
        </div>
        <div className={styles.metric}>
          <div className={`${styles.metricVal} ${styles.rag}`}>{ragStored}</div>
          <div className={styles.metricLabel}>In RAG</div>
        </div>
      </div>

      <div className={styles.tableWrap}>
        <table className={styles.table}>
          <thead>
            <tr>
              {keys.map(k => <th key={k}>{k}</th>)}
            </tr>
          </thead>
          <tbody>
            {records.slice(0, 100).map((r, i) => (
              <tr key={i}>
                {keys.map(k => (
                  <td key={k} title={r[k] ?? ''}>{r[k] ?? '—'}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className={styles.dlRow}>
        <button className={styles.dlBtn} onClick={downloadCSV}>Download CSV</button>
        <button className={styles.dlBtn} onClick={downloadJSON}>Download JSON</button>
      </div>
    </div>
  );
}
