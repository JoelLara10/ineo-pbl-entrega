import { useEffect, useRef, useState } from 'react';
import api from '../services/api';
import { getClinicalCache, setClinicalCache, removeClinicalCache } from '../services/clinicalCache';
const CacheService = { get: async key => getClinicalCache(key), set: async (key, value, ttl) => setClinicalCache(key, value, ttl), remove: async key => removeClinicalCache(key) };
import { adminErrorMessage } from '../utils/medicalFeedback';

// Only the current screen may apply a response. Cache remains in memory.
export default function useMedicalRequests(context) {
  const active = useRef(context);
  const sequence = useRef({});
  const sources = useRef({});
  const visibleData = useRef({});
  const sending = useRef(false);
  const [connection, setConnection] = useState({ status: 'loading', message: '' });
  useEffect(() => {
    active.current = context;
    sources.current = {};
    visibleData.current = {};
    setConnection({ status: 'loading', message: '' });
    return () => { active.current = null; };
  }, [context]);
  const current = () => active.current === context;
  const update = (url, status, message = '', denied = false) => {
    if (!current()) return;
    sources.current[url] = { status, message, denied };
    const values = Object.values(sources.current);
    setConnection(values.find(value => value.denied) || values.find(value => value.status === 'error') ||
      values.find(value => value.status === 'cache') || values.find(value => value.status === 'refreshing') || { status: 'remote', message: '' });
  };
  const load = async (url, apply, shape = 'array') => {
    const generation = sequence.current[url] = (sequence.current[url] || 0) + 1;
    const fresh = () => current() && sequence.current[url] === generation;
    const valid = value => typeof shape === 'function' ? shape(value) : shape === 'array' ? Array.isArray(value) : value && typeof value === 'object' && !Array.isArray(value);
    try {
      const cached = await CacheService.get('medical_qa_' + url);
      if (!fresh()) return null;
      if (valid(cached)) {
        visibleData.current[url] = cached;
        apply(cached);
        update(url, 'refreshing');
      }
      const response = await api.get(url);
      if (!valid(response.data)) throw new Error('Invalid response');
      if (!fresh()) return;
      visibleData.current[url] = response.data;
      apply(response.data);
      await CacheService.set('medical_qa_' + url, response.data, 120000);
      if (!fresh()) return;
      update(url, 'remote');
      return response.data;
    } catch (error) {
      if (!fresh()) return;
      const denied = [401, 403].includes(error?.response?.status) || error?.code === 'ERR_SESSION_CHANGED';
      if (denied) { await CacheService.remove('medical_qa_' + url); delete visibleData.current[url]; if (fresh() && shape === 'array') apply([]); }
      const cached = denied ? null : visibleData.current[url] ?? await CacheService.get('medical_qa_' + url);
      if (!fresh()) return;
      if (valid(cached)) {
        if (visibleData.current[url] !== cached) apply(cached);
        update(url, 'cache');
        return cached;
      } else {
        update(url, 'error', adminErrorMessage(error, 'No se pudo cargar la información. Revisa tu conexión y vuelve a intentar.'), denied);
      }
      return null;
    }
  };
  return { connection, load, current, sending, sourceFor: url => sources.current[url]?.status, fail: (message, denied = false) => { if (current()) setConnection({status: 'error', message, denied}); } };
}
