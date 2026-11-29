import { FiRefreshCw } from 'react-icons/fi';
import { useTranslation } from 'react-i18next';

export default function MedicalRefreshButton({ onClick, disabled }) {
  const { t } = useTranslation();
  return <button type="button" onClick={onClick} disabled={disabled}
    aria-label={t('common.reload')} title={t('common.reload')}
    style={{width:44,height:44,border:'1px solid rgba(255,255,255,0.25)',borderRadius:12,
      background:'rgba(255,255,255,0.12)',color:'#fff',display:'grid',placeItems:'center',
      cursor:disabled?'default':'pointer',opacity:disabled?0.65:1}}>
    <FiRefreshCw size={18} aria-hidden="true" />
  </button>;
}
