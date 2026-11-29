// @vitest-environment jsdom
import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import Upload from '../components/UploadResultForm';
import Edit from '../components/EditResultForm';
import View from '../components/ViewResultForm';
import api from '../services/api';
import { clearClinicalCache } from '../services/clinicalCache';
vi.mock('../services/api', () => ({ default: { get: vi.fn(), post: vi.fn(), put: vi.fn() } }));
vi.mock('react-i18next', () => ({ useTranslation: () => ({ t: key => key }) }));
beforeEach(() => { vi.clearAllMocks(); clearClinicalCache(); vi.spyOn(window, 'alert').mockImplementation(() => {}); });
afterEach(() => { cleanup(); vi.restoreAllMocks(); });
function show(Form) { return render(<MemoryRouter initialEntries={['/form?id_examen=990']}><Form /></MemoryRouter>); }
it.each([Upload, Edit, View])('recovers after a safe connection failure using the header icon', async Form => {
  api.get.mockRejectedValue(new Error('private mongodb password'));
  show(Form);
  await waitFor(() => expect(screen.getByRole('alert').textContent).toMatch(/conexión/));
  expect(document.body.textContent).not.toContain('password');
  api.get.mockResolvedValue({ data: Form === View ? [] : { paciente: 'QA SINTETICO', archivos: [] } });
  fireEvent.click(screen.getByRole('button', { name: 'common.reload' }));
  await waitFor(() => expect(screen.queryByRole('alert')).toBeNull());
});
it.each([Upload, Edit])('keeps the draft and shows only the cached connection card on a failed reload', async Form => {
  api.get.mockResolvedValue({ data: { paciente: 'QA SINTETICO', archivos: ['qa.pdf'], observaciones: 'original' } });
  show(Form);
  await screen.findByText('QA SINTETICO', { exact: false });
  const draft = screen.getByRole('textbox');
  fireEvent.change(draft, { target: { value: 'BORRADOR QA SIN ENVIAR' } });
  api.get.mockRejectedValue(new Error('Network Error'));
  fireEvent.click(screen.getByRole('button', { name: 'common.reload' }));
  await screen.findByText('common.cachedDataWarning');
  expect(draft.value).toBe('BORRADOR QA SIN ENVIAR');
  expect(api.post).not.toHaveBeenCalled(); expect(api.put).not.toHaveBeenCalled();
});
it('offers an authenticated PDF download without a blocked embedded frame', async () => {
  const create = vi.fn(() => 'blob:qa-pdf');
  vi.stubGlobal('URL', { createObjectURL: create, revokeObjectURL: vi.fn() });
  api.get.mockImplementation(url => Promise.resolve({ data: url.includes('/results/file')
    ? new Blob(['%PDF-1.4 QA SINTETICO'], { type: 'application/pdf' })
    : [{ nombre: 'qa.pdf', tipo: 'pdf' }] }));
  show(View);
  const link = await screen.findByRole('link', { name: 'studies.downloadPdf' });
  expect(link.getAttribute('href')).toBe('blob:qa-pdf');
  expect(link.getAttribute('download')).toBe('qa.pdf');
  expect(document.querySelector('iframe')).toBeNull();
  expect(api.get.mock.calls.find(([url]) => url.includes('/results/file'))[1].responseType).toBe('blob');
  cleanup(); vi.unstubAllGlobals();
});
it('retries the same attachment after a connection failure using refresh', async () => {
  vi.stubGlobal('URL', { createObjectURL: () => 'blob:qa-recovered', revokeObjectURL: vi.fn() });
  let connected = false;
  api.get.mockImplementation(url => url.includes('/results/file')
    ? connected ? Promise.resolve({ data: new Blob(['%PDF-1.4'], { type: 'application/pdf' }) }) : Promise.reject(new Error('Network Error'))
    : Promise.resolve({ data: [{ nombre: 'qa.pdf', tipo: 'pdf' }] }));
  show(View);
  await screen.findByText('studies.couldNotLoadFiles');
  connected = true;
  fireEvent.click(screen.getByRole('button', { name: 'common.reload' }));
  expect((await screen.findByRole('link', { name: 'studies.downloadPdf' })).getAttribute('href')).toBe('blob:qa-recovered');
  cleanup(); vi.unstubAllGlobals();
});
