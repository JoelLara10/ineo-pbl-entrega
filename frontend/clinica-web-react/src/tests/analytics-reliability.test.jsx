// @vitest-environment jsdom
import React from 'react';
import { act, cleanup, fireEvent, render, renderHook, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import useAnalysisResource from '../hooks/useAnalysisResource';
import SparkAnalysisScreen from '../pages/spark/SparkAnalysisScreen';
import { clearClinicalCache, getClinicalCache, setClinicalCache } from '../services/clinicalCache';
import { sparkService } from '../services/sparkService';
vi.mock('../services/sparkService', () => ({ sparkService: {
  getResults: vi.fn(), getStatus: vi.fn(), getOptions: vi.fn(), run: vi.fn(), getImage: vi.fn(),
} }));
const { t } = vi.hoisted(() => ({ t: key => key }));
vi.mock('react-i18next', () => ({ useTranslation: () => ({ t, i18n: { language: 'es' } }) }));
vi.mock('react-router-dom', () => ({ useNavigate: () => vi.fn() }));
beforeEach(() => { clearClinicalCache(); vi.clearAllMocks(); URL.revokeObjectURL = vi.fn(); sparkService.getOptions.mockResolvedValue({areas: []}); });
afterEach(() => { cleanup(); vi.useRealTimers(); });
const deferred = () => { let resolve, reject; const promise = new Promise((yes, no) => { resolve = yes; reject = no; }); return {promise, resolve, reject}; };
const snapshot = total => ({available: true, summary: {total}, metadata: {filters: {}}});
const status = {state: 'completed', running: false};
const valid = value => typeof value?.total === 'number';
it('shows the cached snapshot before the API resolves and replaces it with fresh data', async () => {
 setClinicalCache('analysis:analytics', {total: 1}); const pending = deferred(); const apply = vi.fn();
 const {result} = renderHook(() => useAnalysisResource('analytics')); let request;
 await act(async () => { request = result.current.load(() => pending.promise, apply, valid); });
 expect(apply).toHaveBeenLastCalledWith({total: 1}); expect(result.current.connection.status).toBe('refreshing');
 await act(async () => { pending.resolve({total: 2}); await request; });
 expect(apply).toHaveBeenLastCalledWith({total: 2}); expect(result.current.connection.status).toBe('remote');
});
it('retains a visible snapshot offline, then recovers without clearing it', async () => {
 const {result} = renderHook(() => useAnalysisResource('met')); const apply = vi.fn();
 await act(async () => { await result.current.load(async () => ({total: 1}), apply, valid); });
 await act(async () => { await result.current.load(async () => { throw new Error('offline'); }, apply, valid); });
 expect(result.current.connection.status).toBe('cache'); expect(apply).toHaveBeenLastCalledWith({total: 1});
 await act(async () => { await result.current.load(async () => ({total: 2}), apply, valid); });
 expect(result.current.connection.status).toBe('remote'); expect(apply).toHaveBeenLastCalledWith({total: 2});
});
it('rejects unauthorized cached data and purges the denied resource', async () => {
 setClinicalCache('analysis:clinical', {total: 1}); const {result} = renderHook(() => useAnalysisResource('clinical'));
 let reply; await act(async () => { reply = await result.current.load(async () => { throw {response: {status: 403}}; }, vi.fn(), valid); });
 expect(reply.data).toBeNull(); expect(reply.denied).toBe(true); expect(getClinicalCache('analysis:clinical')).toBeNull();
});
it('does not apply or cache an old analysis response after changing modules', async () => {
 const old = deferred(); const apply = vi.fn();
 const {result, rerender} = renderHook(({kind}) => useAnalysisResource(kind), {initialProps: {kind: 'analytics'}}); let request;
 await act(async () => { request = result.current.load(() => old.promise, apply, valid); });
 rerender({kind: 'clinical'});
 await act(async () => { old.resolve({total: 99}); await request; });
 expect(apply).not.toHaveBeenCalled(); expect(getClinicalCache('analysis:analytics')).toBeNull();
});
it('ignores an older refresh that resolves after the latest refresh', async () => {
 const old = deferred(); const apply = vi.fn(); const {result} = renderHook(() => useAnalysisResource('met')); let request;
 await act(async () => { request = result.current.load(() => old.promise, apply, valid); });
 await act(async () => { await result.current.load(async () => ({total: 2}), apply, valid); });
 await act(async () => { old.resolve({total: 1}); await request; });
 expect(apply).toHaveBeenCalledTimes(1); expect(getClinicalCache('analysis:met')).toEqual({total: 2});
});
it('preserves edited filters while replacing a cached snapshot in the background', async () => {
 setClinicalCache('analysis:analytics', {results: snapshot(1), currentStatus: status}); const pending = deferred();
 sparkService.getResults.mockReturnValue(pending.promise); sparkService.getStatus.mockResolvedValue(status);
 render(<SparkAnalysisScreen type="analytics" />);
 await screen.findByText('common.cachedDataRefreshing');
 fireEvent.change(screen.getByLabelText('analysisTools.filters.from'), {target: {value: '2026-11-01'}});
 await act(async () => { pending.resolve(snapshot(2)); });
 expect(screen.getByLabelText('analysisTools.filters.from').value).toBe('2026-11-01');
 expect(await screen.findByText('common.remoteDataLoaded')).toBeTruthy();
});
it('does not expose internal errors or runtime logs in failed analyses', async () => {
 sparkService.getResults.mockResolvedValue({available:false});
 sparkService.getStatus.mockResolvedValue({state:'failed', running:false, error:'MongoDB password=private', log:'private-runtime-log'});
 render(<SparkAnalysisScreen type="clinical" />);
 await screen.findByText('spark.states.failed.title');
 expect(screen.queryByText(/private/)).toBeNull(); expect(screen.getByText('spark.states.failed.hint')).toBeTruthy();
});
it('rejects malformed responses instead of crashing the analysis screen', async () => {
 sparkService.getResults.mockResolvedValue(null); sparkService.getStatus.mockResolvedValue(null);
 render(<SparkAnalysisScreen type="met" />);
 await screen.findByRole('alert'); expect(screen.queryByText('spark.states.notRun.title')).toBeNull();
});
it('does not overlap status polls while a previous status request is pending', async () => {
 vi.useFakeTimers(); const pending = deferred();
 sparkService.getResults.mockResolvedValue({available:false});
 sparkService.getStatus.mockResolvedValueOnce({state:'running', running:true}).mockReturnValue(pending.promise);
 render(<SparkAnalysisScreen type="analytics" />);
 await act(async () => { await Promise.resolve(); await Promise.resolve(); });
 await act(async () => { await vi.advanceTimersByTimeAsync(9000); });
 expect(sparkService.getStatus).toHaveBeenCalledTimes(2);
});
it('does not apply a late run response to a different analysis screen', async () => {
 const pending = deferred(); sparkService.run.mockReturnValue(pending.promise);
 sparkService.getResults.mockResolvedValue({available:false}); sparkService.getStatus.mockResolvedValue(status);
 const view = render(<SparkAnalysisScreen type="analytics" />);
 await screen.findByText('spark.states.empty.title');
 fireEvent.click(screen.getByRole('button', {name:'spark.run'}));
 await waitFor(() => expect(sparkService.run).toHaveBeenCalledTimes(1));
 sparkService.getResults.mockResolvedValue(snapshot(42));
 view.rerender(<SparkAnalysisScreen type="clinical" />);
 await screen.findByText('42');
 await act(async () => { pending.resolve({status:{state:'running',running:true}}); });
 expect(screen.queryByText('spark.states.processing.title')).toBeNull();
 expect(screen.getByText('42')).toBeTruthy();
});
it('hides the prior snapshot when execution is denied after permissions change', async () => {
 sparkService.getResults.mockResolvedValue(snapshot(42)); sparkService.getStatus.mockResolvedValue(status);
 sparkService.run.mockRejectedValue({response:{status:403}});
 render(<SparkAnalysisScreen type="analytics" />);
 await screen.findByText('42'); fireEvent.click(screen.getByRole('button',{name:'spark.run'}));
 await screen.findByRole('alert');
 expect(screen.queryByText('42')).toBeNull(); expect(getClinicalCache('analysis:analytics')).toBeNull();
});
it('keeps working charts visible when another image fails and allows retrying', async () => {
 sparkService.getResults.mockResolvedValue({available:true, visualizations:[
  {filename:'ok.png',name:'Working chart',url:'/ok'}, {filename:'retry.png',name:'Retried chart',url:'/retry'},
 ]}); sparkService.getStatus.mockResolvedValue(status);
 let failed = true;
 sparkService.getImage.mockImplementation(async url => { if(url==='/retry' && failed) throw new Error('private'); return 'blob:'+url; });
 render(<SparkAnalysisScreen type="clinical" />);
 await screen.findByRole('img',{name:'Working chart'}); await screen.findByRole('alert');
 expect(screen.queryByText('private')).toBeNull(); failed = false;
 fireEvent.click(screen.getByRole('button',{name:'common.retry'}));
 await screen.findByRole('img',{name:'Retried chart'});
 expect(screen.queryByRole('alert')).toBeNull();
});
