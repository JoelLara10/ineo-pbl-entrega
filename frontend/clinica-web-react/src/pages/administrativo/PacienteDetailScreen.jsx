import MedicalConnectionStatus from '../../components/MedicalConnectionStatus';
import { adminErrorMessage } from '../../utils/adminError';
import { useDebouncedSearch } from '../../hooks/usePageRevalidation';
import { useCallback, useEffect, useMemo, useState, useRef } from 'react';
import { FiDownload, FiPlus, FiSearch, FiTrash2 } from 'react-icons/fi';
import { useLocation, useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import adminService from '../../services/adminService';
import { clearAdminCache, getAdminCache, setAdminCache } from '../../services/adminCache';
import AdminLayout from './AdminLayout';
import useAdminData from './useAdminData';
import { formatRegionalNumber } from '../../i18n/regional';

const LIMIT = 5;
const catalogId = (item) => item.id_serv ?? item.item_id ?? item.id_servicio ?? item.id_medicamento ?? item.id;
const catalogLabel = (item) => item.nombre || item.name || item.descripcion || item.serv_desc || item.item_name;
const documentDefaults = [
  ['initial-sheet', 'initialSheet'], ['front-sheet', 'frontSheet'], ['contract', 'contract'],
  ['consent', 'consent'], ['identification-sheet', 'identificationSheet'],
];
const accountsFrom = (value) => Array.isArray(value) ? value : value?.activeAccounts || value?.accounts || value?.data || [];
export default function PacienteDetailScreen() {
  const { t, i18n } = useTranslation();
  const location = useLocation();
  const navigate = useNavigate();
  const { id } = useParams();
  const selected = location.state?.patient || {};
  const selectedAttention = selected.id_atencion || selected.idAtencion || selected.attention;
  const selectedRecord = selected.Id_exp || selected.id_exp || selected.record || id;
  const [search, setSearch] = useState('');
  const [requestedPage, setPage] = useState(1);
  const [attention, setAttention] = useState(selectedAttention || '');
  const [account, setAccount] = useState(null);
  const [accountStatus, setAccountStatus] = useState('loading');
  const [accountDenied, setAccountDenied] = useState(false);
  const accountRequest = useRef(0);
  useEffect(() => () => { accountRequest.current++; }, []);
  const [options, setOptions] = useState({ servicios: [], medicamentos: [] });
  const [charge, setCharge] = useState({ type: 'service', id: '', description: '', quantity: 1 });
  const [busy, setBusy] = useState('');
  const [message, setMessage] = useState('');
  const query = useDebouncedSearch(search, 400);
  const loader = useCallback(() => adminService.getAccounts(query), [query]);
  const listState = useAdminData(`accounts:${query.toLowerCase() || 'all'}:complete`, loader, []);
  const filtered = useMemo(() => accountsFrom(listState.data).filter((item) => !search || Object.values(item).join(' ').toLowerCase().includes(search.toLowerCase())), [listState.data, search]);

  const page = Math.min(requestedPage, Math.max(1, Math.ceil(filtered.length / LIMIT)));

  const loadAccount = useCallback(async (idAttention) => {
    if (!idAttention) return;
    const version = ++accountRequest.current;
    const key = `account:${idAttention}`;
    const cached = getAdminCache(key);
    const cachedOptions = getAdminCache('account-options');
    setBusy('account'); setMessage(''); setAccountDenied(false);
    if (cached) {
      setAccount(cached.data); setOptions(cachedOptions?.data || {});
      setAttention(idAttention); setBusy(''); setAccountStatus('refreshing');
    }
    try {
      const [value, opts] = await Promise.all([adminService.getAccount(idAttention), adminService.getOptions()]);
      if (version !== accountRequest.current) return;
      setAccount(value); setOptions(opts || {}); setAttention(idAttention);
      setAdminCache(key, value); setAdminCache('account-options', opts || {}); setAccountStatus('remote');
    } catch (error) {
      if (version !== accountRequest.current) return;
      const denied = [401, 403].includes(error?.response?.status) || error?.code === 'ERR_SESSION_CHANGED';
      if (denied) { setAccount(null); setOptions({}); setAccountDenied(true); }
      if (cached && !denied) { setAccountStatus('cache'); }
      else { setAccountStatus('error'); setMessage(adminErrorMessage(error, t)); }
    } finally { if (version === accountRequest.current) setBusy(''); }
  }, [t]);
  useEffect(() => { if (selectedAttention) loadAccount(selectedAttention); }, [loadAccount, selectedAttention]);

  const currency = (value) => formatRegionalNumber(value || 0, i18n.language, { style: 'currency', currency: 'MXN' });
  const patient = account?.patient && typeof account.patient === 'object' ? account.patient : account || selected;
  const charges = account?.charges || account?.items || [];
  const documents = account?.documents?.length ? account.documents : documentDefaults.map(([key, label]) => ({
    key, title: t(`administrative.${label}`), endpoint: selectedRecord && attention ? `/api/v1/pdf/${key}/${selectedRecord}/${attention}` : '', filename: `${key}_${attention}.pdf`,
  }));
  const reloadAll = async () => { await listState.reload(); if (attention) await loadAccount(attention); };
  const addCharge = async () => {
    if (!attention || busy) return;
    const quantity = Number(charge.quantity);
    if ((!charge.id && !charge.description) || !Number.isInteger(quantity) || quantity < 1) {
      setMessage(t('administrative.errors.charge', 'Selecciona un concepto y una cantidad entera mayor que cero.'));
      return;
    }
    setMessage('');
    setBusy('charge');
    try {
      const value = await adminService.addCharge(attention, { type: charge.type, ...(charge.type === 'service' ? { id_serv: charge.id || undefined } : { item_id: charge.id || undefined }), description: charge.description || undefined, quantity });
      setAccount(value); void listState.reload(); setCharge({ type: 'service', id: '', description: '', quantity: 1 });
    } catch (error) { setMessage(adminErrorMessage(error, t)); } finally { setBusy(''); }
  };
  const removeCharge = async (chargeId) => {
    if (!window.confirm(t('administrative.confirmRemoveCharge'))) return;
    try { await adminService.removeCharge(attention, chargeId); await loadAccount(attention); await listState.reload(); } catch (error) { setMessage(adminErrorMessage(error, t)); }
  };
  const closeAccount = async () => {
    if (!attention || busy === 'close') return;
    if (!window.confirm(t('administrative.confirmCloseAccount'))) return;
    setBusy('close');
    setMessage('');
    try {
      await adminService.closeAccount(attention);
      clearAdminCache();
      navigate('/pacientes', { replace: true });
    } catch (error) {
      setMessage(adminErrorMessage(error, t));
    } finally {
      setBusy('');
    }
  };
  const download = async (file) => {
    setMessage('');
    setBusy(file.key);
    try { await adminService.downloadDocument(file); } catch (error) { setMessage(adminErrorMessage(error, t)); } finally { setBusy(''); }
  };
  const total = account?.total ?? charges.reduce((sum, item) => sum + Number(item.quantity || 1) * Number(item.price || item.amount || 0), 0);
  const paid = account?.advance ?? account?.total_paid ?? 0;

  if (accountDenied) return <AdminLayout title={t('administrative.patientAccount')}><MedicalConnectionStatus status="error" message={message} /></AdminLayout>;
  return <AdminLayout title={t('administrative.patientAccount')} subtitle={patient?.name || patient?.patient || t('administrative.selectAccount')} onRefresh={reloadAll} refreshing={listState.refreshing} updatedAt={listState.updatedAt}>
    <MedicalConnectionStatus status={accountStatus === 'error' ? 'loading' : accountStatus} />
    {listState.error && <div role="alert" className="adm-alert">{listState.error}</div>}
    {listState.loading && <div role="status" className="adm-loading">{t('common.loading')}</div>}
    {message && <div role="alert" className="adm-alert">{message}</div>}
    <section className="adm-panel adm-section"><div className="adm-section-head"><h2>{t('administrative.accounts')}</h2><span className="adm-badge">{filtered.length}</span></div><div className="adm-toolbar"><div className="adm-search"><FiSearch /><input value={search} onChange={(event) => { setSearch(event.target.value); setPage(1); }} placeholder={t('administrative.searchAccounts')} /></div></div>
      <div className="adm-table-wrap"><table className="adm-table"><thead><tr><th>{t('administrative.account')}</th><th>{t('administrative.record')}</th><th>{t('administrative.patient')}</th><th>{t('administrative.area')}</th><th>{t('administrative.balance')}</th><th>{t('common.actions')}</th></tr></thead><tbody>{filtered.slice((page - 1) * LIMIT, page * LIMIT).map((item, index) => <tr key={item.id_atencion || item.attention || index}><td>{item.attention || item.id_atencion}</td><td>{item.record || item.Id_exp}</td><td>{item.patient || item.name}</td><td>{item.area || item.bed || '-'}</td><td>{currency(item.balance ?? item.pending)}</td><td><button className="adm-button" onClick={() => loadAccount(item.id_atencion || item.attention)}>{t('administrative.openAccount')}</button></td></tr>)}</tbody></table></div>
      <div className="adm-pagination"><button disabled={page === 1} onClick={() => setPage(page - 1)}>‹</button><span>{page} / {Math.max(1, Math.ceil(filtered.length / LIMIT))}</span><button disabled={page >= Math.ceil(filtered.length / LIMIT)} onClick={() => setPage(page + 1)}>›</button></div>
    </section>
    {busy === 'account' && <div className="adm-loading">{t('common.loading')}</div>}
    {account && <><div className="adm-summary"><div className="adm-stat"><span>{t('administrative.subtotal')}</span><strong>{currency(account.subtotal)}</strong></div><div className="adm-stat"><span>{t('administrative.tax')}</span><strong>{currency(account.iva || account.tax)}</strong></div><div className="adm-stat"><span>{t('administrative.total')}</span><strong>{currency(total)}</strong></div><div className="adm-stat"><span>{t('administrative.balance')}</span><strong>{currency(account.balance ?? total - paid)}</strong></div></div>
      <section className="adm-panel adm-section"><h2>{t('administrative.addCharge')}</h2><div className="adm-form-grid"><div className="adm-field"><label htmlFor="charge-type">{t('administrative.chargeType')}</label><select id="charge-type" value={charge.type} onChange={(e) => setCharge({ ...charge, type: e.target.value, id: '' })}><option value="service">{t('administrative.service')}</option><option value="medicine">{t('administrative.medicine')}</option></select></div><div className="adm-field"><label htmlFor="charge-item">{t('administrative.item')}</label><select id="charge-item" value={charge.id} onChange={(e) => setCharge({ ...charge, id: e.target.value })}><option value="">{t('common.select')}</option>{(charge.type === 'service' ? options.servicios || [] : options.medicamentos || []).map((item) => <option key={catalogId(item)} value={catalogId(item)}>{catalogLabel(item)}</option>)}</select></div><div className="adm-field"><label htmlFor="charge-quantity">{t('administrative.quantity')}</label><input id="charge-quantity" type="number" min="1" value={charge.quantity} onChange={(e) => setCharge({ ...charge, quantity: e.target.value })} /></div></div><div className="adm-toolbar"><button className="adm-button adm-button-success" onClick={addCharge} disabled={busy === 'charge'}><FiPlus />{t('administrative.add')}</button></div></section>
      <section className="adm-panel adm-section"><h2>{t('administrative.charges')}</h2><div className="adm-table-wrap"><table className="adm-table"><thead><tr><th>{t('administrative.description')}</th><th>{t('administrative.quantity')}</th><th>{t('administrative.price')}</th><th>{t('administrative.amount')}</th><th>{t('common.actions')}</th></tr></thead><tbody>{charges.map((item, index) => <tr key={item.id || item.charge_id || index}><td>{item.description || item.descripcion || item.nombre}</td><td>{item.quantity ?? item.cantidad ?? 1}</td><td>{currency(item.price ?? item.precio)}</td><td>{currency(item.amount ?? item.subtotal ?? Number(item.quantity ?? item.cantidad ?? 1) * Number(item.price ?? item.precio ?? 0))}</td><td><button aria-label={t('common.delete', 'Eliminar')} className="adm-button adm-button-danger" onClick={() => removeCharge(item.id || item.charge_id)}><FiTrash2 /></button></td></tr>)}</tbody></table></div></section>
      <section className="adm-panel adm-section"><h2>{t('administrative.documents')}</h2><div className="adm-documents">{documents.map((file) => <button className="adm-document" key={file.key || file.endpoint} onClick={() => download(file)} disabled={!file.endpoint || busy === file.key}><FiDownload /> <strong>{file.title || t(`administrative.${file.key}`)}</strong></button>)}</div></section>
      <div className="adm-toolbar"><button className="adm-button adm-button-danger" onClick={closeAccount} disabled={busy === 'close'}>{busy === 'close' ? t('common.loading') : t('administrative.closeAccount')}</button></div>
    </>}
  </AdminLayout>;
}
