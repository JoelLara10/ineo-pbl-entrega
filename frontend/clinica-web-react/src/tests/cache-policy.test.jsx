// @vitest-environment jsdom
import React from 'react';
import { act, cleanup, render, renderHook, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import useMedicalRequests from '../hooks/useMedicalRequests';
import useAdminData from '../pages/administrativo/useAdminData';
import { clearClinicalCache, setClinicalCache } from '../services/clinicalCache';
import { setAdminCache } from '../services/adminCache';
import api from '../services/api';
import Vitals from '../pages/enfermeria/EnfermeriaVitalSignsScreen';
import Notes from '../pages/enfermeria/EnfermeriaNoteScreen';
import Medications from '../pages/enfermeria/EnfermeriaMedicationsScreen';
import Assessment from '../pages/enfermeria/EnfermeriaAssessmentScreen';
import Balance from '../pages/enfermeria/EnfermeriaFluidBalanceScreen';
import Care from '../pages/enfermeria/EnfermeriaCareScreen';
import MedicalList from '../pages/medico/MedicoScreen';
import NursingList from '../pages/enfermeria/EnfermeriaScreen';
const { t } = vi.hoisted(() => ({ t: key => key }));
vi.mock('../services/api', () => ({ default: { get: vi.fn(), post: vi.fn() } }));
vi.mock('react-i18next', () => ({ useTranslation: () => ({ t, i18n: { language: 'es' } }) }));
vi.mock('react-router-dom', () => ({ useLocation: () => ({ state: {} }), useNavigate: () => vi.fn() }));
vi.mock('../context/PatientContext', () => ({ usePatient: () => ({ selectedPatient: { id_atencion: 1, Id_exp: 1 } }) }));
vi.mock('../context/AuthContext', () => ({ useAuth: () => ({ user: { username: 'QA' } }) }));
beforeEach(() => { clearClinicalCache(); vi.clearAllMocks(); });
afterEach(cleanup);
it.each([['Medical', MedicalList], ['Nursing', NursingList]])('%s list shows its cached patient before the API responds', async (_name, Component) => {
 const data = { beds_consulta: [{ id_cama: 1, id_atencion: 1, Id_exp: 1, nom_pac: 'QA CACHE', estatus: 'OCUPADA', tiene_atencion: true }], beds_preparacion: [], beds_recuperacion: [] };
 setClinicalCache('medical_qa_/medico', data);
 let resolve; api.get.mockImplementation(() => new Promise(done => { resolve = done; }));
 render(<Component />);
 await screen.findByText('QA CACHE');
 expect(screen.getByText('common.cachedDataRefreshing')).toBeTruthy();
 await act(async () => { resolve({ data: { beds_consulta: [], beds_preparacion: [], beds_recuperacion: [] } }); });
 await waitFor(() => expect(screen.queryByText('QA CACHE')).toBeNull());
});
it.each([
 ['signos', Vitals, 'vital-signs'], ['notas', Notes, 'nursing-notes'], ['medicamentos', Medications, 'medications'],
 ['valoración', Assessment, 'nursing-assessment'], ['balance', Balance, 'fluid-balance'], ['cuidados', Care, 'nursing-care'],
])('%s: displays cached data while the API is still pending, then revalidates', async (_name, Component, endpoint) => {
 setClinicalCache('medical_qa_/appointments/1/' + endpoint, []);
 let resolve; api.get.mockImplementation(() => new Promise(done => { resolve = done; }));
 render(<Component />);
 await screen.findByText('common.cachedDataRefreshing');
 expect(api.get).toHaveBeenCalledWith('/appointments/1/' + endpoint);
 await act(async () => { resolve({ data: [] }); });
 await screen.findByText('common.remoteDataLoaded');
 expect(screen.queryByText('common.cachedDataRefreshing')).toBeNull();
});
it('reuses an existing Medical/Studies resource before a delayed API response', async () => {
 const previous = [{ id: 1 }], next = [{ id: 2 }];
 setClinicalCache('medical_qa_/exams/1/files?type=LABORATORIO', previous);
 let resolve; api.get.mockImplementation(() => new Promise(done => { resolve = done; }));
 const { result } = renderHook(() => useMedicalRequests('patient:1')); const applied = vi.fn(); let request;
 await act(async () => { request = result.current.load('/exams/1/files?type=LABORATORIO', applied); });
 expect(applied).toHaveBeenLastCalledWith(previous); expect(result.current.connection.status).toBe('refreshing');
 await act(async () => { resolve({ data: next }); await request; });
 expect(applied).toHaveBeenLastCalledWith(next); expect(result.current.connection.status).toBe('remote');
});
it('expired entries wait for fresh data instead of displaying another old snapshot', async () => {
 setClinicalCache('medical_qa_/appointments/1/medical-notes', [{ id: 1 }], -1);
 let resolve; api.get.mockImplementation(() => new Promise(done => { resolve = done; }));
 const { result } = renderHook(() => useMedicalRequests('patient:1')); const applied = vi.fn(); let request;
 await act(async () => { request = result.current.load('/appointments/1/medical-notes', applied); });
 expect(applied).not.toHaveBeenCalled();
 await act(async () => { resolve({ data: [] }); await request; }); expect(applied).toHaveBeenCalledWith([]);
});
it('Administration displays its cached response immediately and replaces it after revalidation', async () => {
 setAdminCache('qa-patients', { groups: [{ id: 1 }] });
 let resolve; const loader = vi.fn(() => new Promise(done => { resolve = done; }));
 const { result } = renderHook(() => useAdminData('qa-patients', loader, { groups: [] }));
 await waitFor(() => expect(result.current.data.groups[0]?.id).toBe(1));
 expect(result.current.loading).toBe(false);
 await act(async () => { resolve({ groups: [{ id: 2 }] }); });
 expect(result.current.data.groups[0].id).toBe(2);
});
