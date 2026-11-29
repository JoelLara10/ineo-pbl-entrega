import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { getClinicalCache, setClinicalCache, removeClinicalCache } from '../services/clinicalCache';
import { adminErrorMessage } from '../utils/medicalFeedback';

// Analysis snapshots are temporary and share the session-wide invalidation policy.
export default function useAnalysisResource(key) {
  const scope = useMemo(() => ({ key }), [key]);
  const active = useRef(scope);
  active.current = scope;
  const sequence = useRef(0);
  const visible = useRef(null);
  const [connection, setConnection] = useState({ status: 'loading' });
  const current = useCallback(() => active.current === scope, [scope]);
  const rejectAccess = useCallback(error => {
    const denied = [401, 403].includes(error?.response?.status) || error?.code === 'ERR_SESSION_CHANGED';
    if (!denied || !current()) return false;
    visible.current = null;
    removeClinicalCache(`analysis:${key}`);
    setConnection({ status: 'error', message: adminErrorMessage(error), denied: true });
    return true;
  }, [current, key]);
  useEffect(() => {
    active.current = scope;
    visible.current = null;
    setConnection({ status: 'loading' });
    return () => { if (active.current === scope) active.current = null; };
  }, [scope]);
  const load = useCallback(async (loader, apply, valid) => {
    if (!current()) return { stale: true };
    const request = ++sequence.current;
    const fresh = () => current() && request === sequence.current;
    const cacheKey = `analysis:${key}`;
    const cached = getClinicalCache(cacheKey);
    if (valid(cached)) {
      visible.current = cached;
      apply(cached);
      setConnection({ status: 'refreshing' });
    }
    try {
      const value = await loader();
      if (!fresh()) return { stale: true };
      if (!valid(value)) throw new Error('invalid_analysis_response');
      visible.current = value;
      setClinicalCache(cacheKey, value, 120000);
      apply(value);
      setConnection({ status: 'remote' });
      return { data: value };
    } catch (error) {
      if (!fresh()) return { stale: true };
      const denied = [401, 403].includes(error?.response?.status) || error?.code === 'ERR_SESSION_CHANGED';
      if (denied) { visible.current = null; removeClinicalCache(cacheKey); }
      const copy = denied ? null : visible.current;
      const message = adminErrorMessage(error);
      setConnection({ status: valid(copy) ? 'cache' : 'error', message, denied });
      return { data: copy, error, denied };
    }
  }, [current, key]);
  return { connection, load, current, rejectAccess };
}
