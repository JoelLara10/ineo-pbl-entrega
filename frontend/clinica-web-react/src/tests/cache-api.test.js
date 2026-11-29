// @vitest-environment jsdom
import { beforeEach, afterEach, expect, it, vi } from 'vitest';
import { waitFor } from '@testing-library/react';
import api from '../services/api';
import { clearClinicalCache, getClinicalCache, setClinicalCache } from '../services/clinicalCache';
const originalAdapter = api.defaults.adapter;
beforeEach(() => { localStorage.clear(); localStorage.setItem('@ineo_token', 'QA_SESSION_A'); clearClinicalCache(); api.defaults.adapter = vi.fn(async config => ({ config, data: {}, status: 200, statusText: 'OK', headers: {} })); });
afterEach(() => { api.defaults.adapter = originalAdapter; });
it.each(['post', 'put', 'patch', 'delete'])('%s invalidates cached responses after a successful write', async method => {
 setClinicalCache('qa-history', [{ id: 1 }]); await api.request({ method, url: '/qa-resource' });
 expect(getClinicalCache('qa-history')).toBeNull();
});
it('does not invalidate a useful cached response after a rejected write', async () => {
 setClinicalCache('qa-history', [{ id: 1 }]);
 api.defaults.adapter = async config => { throw { config, response: { status: 400 } }; };
 await expect(api.post('/qa-resource', {})).rejects.toBeTruthy();
 expect(getClinicalCache('qa-history')).toEqual([{ id: 1 }]);
});
it('an older GET is retried after a concurrent write instead of repopulating stale cache', async () => {
 let resolve, firstConfig; let reads = 0;
 api.defaults.adapter = config => {
  if (config.method === 'get' && ++reads === 1) { firstConfig = config; return new Promise(done => { resolve = done; }); }
  return Promise.resolve({ config, data: { revision: 2 }, status: 200, headers: {} });
 };
 const pending = api.get('/qa-resource'); await waitFor(() => expect(resolve).toBeTypeOf('function'));
 await api.post('/qa-resource', {});
 resolve({ config: firstConfig, data: { revision: 1 }, status: 200, headers: {} });
 expect((await pending).data.revision).toBe(2); expect(reads).toBe(2);
});
it.each([false, true])('a late response from another session cannot read or clear the new user cache (failure=%s)', async fail => {
 let resolve, reject, config;
 api.defaults.adapter = value => { config = value; return new Promise((done, failed) => { resolve = done; reject = failed; }); };
 const pending = api.get('/qa-resource'); const rejected = expect(pending).rejects.toMatchObject({ code: 'ERR_SESSION_CHANGED' });
 await waitFor(() => expect(config).toBeTruthy());
 localStorage.setItem('@ineo_token', 'QA_SESSION_B'); setClinicalCache('belongs-to-new-session', [{ id: 2 }]);
 if (fail) reject({ config, response: { status: 401 } }); else resolve({ config, data: [{ id: 1 }], status: 200, headers: {} });
 await rejected;
 expect(localStorage.getItem('@ineo_token')).toBe('QA_SESSION_B'); expect(getClinicalCache('belongs-to-new-session')).toEqual([{ id: 2 }]);
});
