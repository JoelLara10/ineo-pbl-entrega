import { FiCloud, FiCloudOff, FiRefreshCw } from 'react-icons/fi';
import { useTranslation } from 'react-i18next';
export default function MedicalConnectionStatus({ status, message, onRetry }) {
  const { t } = useTranslation();
  if (!['remote', 'cache', 'error', 'refreshing'].includes(status)) return null;
  const remote = status === 'remote';
  const Icon = remote || status === 'refreshing' ? FiCloud : FiCloudOff;
  return <div role={remote || status === 'refreshing' ? 'status' : 'alert'} style={{display:'flex', alignItems:'center', gap:8, marginTop:12, padding:'10px 14px', borderRadius:10, border:'1px solid', borderColor: remote ? '#9ae6b4' : status === 'refreshing' ? '#90cdf4' : status === 'cache' ? '#fbd38d' : '#feb2b2', backgroundColor:remote ? '#f0fff4' : status === 'refreshing' ? '#ebf8ff' : status === 'cache' ? '#fffaf0' : '#fff5f5', color:'#2d3748', fontSize:12}}>
    <Icon size={18} style={{flexShrink:0}} />
    <span>{remote ? t('common.remoteDataLoaded') : status === 'cache' ? t('common.cachedDataWarning') : status === 'refreshing' ? t('common.cachedDataRefreshing') : message}</span>
    {onRetry && ['error', 'cache'].includes(status) && <button type="button" onClick={onRetry} aria-label={t('common.retry')} title={t('common.retry')} style={{ marginLeft: 'auto', border: 0, background: 'transparent', color: 'inherit', cursor: 'pointer', padding: 8 }}><FiRefreshCw size={18} /></button>}
  </div>;
}
