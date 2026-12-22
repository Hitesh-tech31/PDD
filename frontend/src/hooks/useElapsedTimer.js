import { useEffect, useState } from 'react';
import { formatElapsed } from '../utils/formatters';

export function useElapsedTimer(startedAt, active = true) {
  const [elapsed, setElapsed] = useState(() => formatElapsed(startedAt));

  useEffect(() => {
    if (!startedAt || !active) {
      setElapsed(formatElapsed(startedAt));
      return undefined;
    }
    setElapsed(formatElapsed(startedAt));
    const id = setInterval(() => {
      setElapsed(formatElapsed(startedAt));
    }, 1000);
    return () => clearInterval(id);
  }, [startedAt, active]);

  return elapsed;
}
