import { useEffect, useRef } from 'react';
import styles from './LogPanel.module.css';

export default function LogPanel({ logs, progress }) {
  const boxRef = useRef(null);

  useEffect(() => {
    if (boxRef.current) {
      boxRef.current.scrollTop = boxRef.current.scrollHeight;
    }
  }, [logs]);

  return (
    <div className={styles.card}>
      <div className={styles.label}>Live Log</div>
      <div className={styles.progressBar}>
        <div className={styles.progressFill} style={{ width: `${progress}%` }} />
      </div>
      <div className={styles.logBox} ref={boxRef}>
        {logs.map((log, i) => (
          <div key={i} className={`${styles.line} ${styles[log.type] || ''}`}>
            [{log.time}] &nbsp;{log.msg}
          </div>
        ))}
      </div>
    </div>
  );
}
