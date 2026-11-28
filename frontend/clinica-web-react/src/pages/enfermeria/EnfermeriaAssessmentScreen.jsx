import useMedicalRequests from '../../hooks/useMedicalRequests';
import MedicalConnectionStatus from '../../components/MedicalConnectionStatus';
import { adminErrorMessage } from '../../utils/adminError';
import { nursingContextError, validateNursingInput } from '../../utils/nursingValidation';
import { NursingPatientCard, NursingFormCard, NursingHistoryCard } from '../../components/nursing/NursingSections';
import { formatRegionalDate } from '../../i18n/regional';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
  FiArrowLeft,
  FiClipboard,
  FiRefreshCw,
  FiSave,
  FiShield,
} from 'react-icons/fi';
import { usePatient } from '../../context/PatientContext';
import api from '../../services/api';
import { useTranslation } from 'react-i18next';

/**
 * PBL-21: Valoración de Enfermería unificada al patrón visual aprobado
 * (misma estructura que Signos Vitales / Nota de Enfermería).
 * Lógica, endpoints y validaciones sin cambio funcional.
 */
export default function EnfermeriaAssessmentScreen() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const { selectedPatient } = usePatient();
  const idAtencion = location.state?.id_atencion || selectedPatient?.id_atencion;
  const idExp = location.state?.Id_exp || selectedPatient?.Id_exp;

  const [loading, setLoading] = useState(false);
  const [historyError] = useState('');
  const sending = useRef(false);
  const currentAttention = useRef(idAtencion);
  currentAttention.current = idAtencion;
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [history, setHistory] = useState([]);
  const requests = useMedicalRequests(`nursing:${idAtencion}:${idExp}`);
  const [errorMessage, setErrorMessage] = useState('');
  const [formData, setFormData] = useState({
    estado_general: '',
    dolor: '',
    movilidad: '',
    riesgo_caidas: '',
    riesgo_upp: '',
    observaciones: '',
  });

  useEffect(() => { setHistory([]); setFormData({
    estado_general: '',
    dolor: '',
    movilidad: '',
    riesgo_caidas: '',
    riesgo_upp: '',
    observaciones: '',
  }); }, [idAtencion]);

  const patientLabel = useMemo(
    () => `Exp: ${idExp || 'N/A'} | Atención: ${idAtencion || 'N/A'}`,
    [idAtencion, idExp]
  );

  const fieldConfig = useMemo(
    () => [
      {
        key: 'estado_general',
        label: t('nursingAssessment.generalStateLabel'),
        placeholder: t('nursingAssessment.generalStatePlaceholder'),
      },
      {
        key: 'dolor',
        label: t('nursingAssessment.painLabel'),
        placeholder: t('nursingAssessment.painPlaceholder'),
      },
      {
        key: 'movilidad',
        label: t('nursingAssessment.mobilityLabel'),
        placeholder: t('nursingAssessment.mobilityPlaceholder'),
      },
      {
        key: 'riesgo_caidas',
        label: t('nursingAssessment.fallRiskLabel'),
        placeholder: t('nursingAssessment.fallRiskPlaceholder'),
      },
      {
        key: 'riesgo_upp',
        label: t('nursingAssessment.uprRiskLabel'),
        placeholder: t('nursingAssessment.uprRiskPlaceholder'),
      },
    ],
    [t]
  );

  const loadHistory = useCallback(async () => {
    if (!idAtencion) return;
    setLoadingHistory(true);
    const records = await requests.load(`/appointments/${idAtencion}/nursing-assessment`, data => { setHistory(data); setLoadingHistory(false); });
    if (requests.current()) setLoadingHistory(false);
    return records;
  }, [idAtencion, t]);

  useEffect(() => {
    if (!idAtencion) {
      setErrorMessage(t('nursingAssessment.selectPatientFirst', 'Selecciona un paciente primero'));
      return;
    }
    setErrorMessage('');
    loadHistory();
  }, [idAtencion, loadHistory, t]);

  const handleChange = (field, value) => {
    setFormData((current) => ({ ...current, [field]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (sending.current) return;
    if (!idAtencion || loading) return;
    setErrorMessage('');
    if (fieldConfig.some(({ key }) => !formData[key].trim())) {
      setErrorMessage(t('nursingAssessment.requiredFields'));
      return;
    }
    const pain = formData.dolor.trim();
    if (/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/.test(pain) && !(Number(pain) >= 0 && Number(pain) <= 10)) {
      setErrorMessage(t('nursingAssessment.invalidPain'));
      return;
    }
    const contextError = nursingContextError(idAtencion, idExp);
    const checked = validateNursingInput('assessment', formData);
    if (contextError || checked.error) { setErrorMessage(contextError || checked.error); return; }

    sending.current = true;
    setLoading(true);
    try {
      await api.post(`/appointments/${idAtencion}/nursing-assessment`, checked.data);
      if (currentAttention.current !== idAtencion) return;
      setFormData({
        estado_general: '',
        dolor: '',
        movilidad: '',
        riesgo_caidas: '',
        riesgo_upp: '',
        observaciones: '',
      });
      await loadHistory();
      window.alert(t('nursingAssessment.saveSuccess'));
    } catch (error) {
      window.alert(adminErrorMessage(error, t));
    } finally {
      sending.current = false;
      setLoading(false);
    }
  };

  if (requests.connection.denied) return <MedicalConnectionStatus {...requests.connection} onRetry={loadHistory} />;

  return (
    <div style={styles.page}>
      <header style={styles.header}>
        <button type="button" onClick={() => navigate(-1)} style={styles.headerButton} aria-label={t('common.back', 'Volver')}>
          <FiArrowLeft size={20} />
        </button>
        <div>
          <div style={styles.headerEyebrow}>{t('nursingAssessment.eyebrow')}</div>
          <h1 style={styles.headerTitle}>{t('nursingAssessment.title')}</h1>
        </div>
        <div style={styles.headerSpacer} />
      </header>
      <MedicalConnectionStatus {...requests.connection} onRetry={loadHistory} />

      {historyError && <div role="alert" style={{ margin: '16px 0', padding: 16, background: '#fff7ed', color: '#9b1c1c' }}><span>{historyError}</span> <button type="button" disabled={loadingHistory} onClick={() => loadHistory()}>{t('common.retry')}</button></div>}
      <NursingPatientCard theme="assessment" title={t('nursingAssessment.selectedPatient')} label={patientLabel} />

      {errorMessage ? <div role="alert" style={styles.errorCard}>{errorMessage}</div> : null}

      <NursingFormCard theme="assessment" title={t('nursingAssessment.newRecord')} icon={<FiClipboard size={22} />}>
        <form onSubmit={handleSubmit}>
        <p>{t('nursingAssessment.requiredHint')}</p>
        <div style={styles.formGrid}>
          {fieldConfig.map((field) => (
            <label key={field.key} style={styles.fieldGroup}>
              <span style={styles.fieldLabel}>{field.label}</span>
              <input
                style={styles.fieldInput}
                placeholder={field.placeholder}
                value={formData[field.key]}
                required
                maxLength={1000}
                onChange={(event) => handleChange(field.key, event.target.value)}
                disabled={!idAtencion || loading}
              />
            </label>
          ))}
        </div>

        <label style={{ ...styles.fieldGroup, marginTop: 14 }}>
          <span style={styles.fieldLabel}>{t('nursingAssessment.observationsLabel')}</span>
          <textarea
            style={styles.textArea}
            rows={4}
            placeholder={t('nursingAssessment.observationsPlaceholder')}
            value={formData.observaciones}
            maxLength={1000}
            onChange={(event) => handleChange('observaciones', event.target.value)}
            disabled={!idAtencion || loading}
          />
        </label>

        <div style={styles.cardFooter}>
          <button type="button" style={styles.secondaryButton} onClick={loadHistory} disabled={!idAtencion || loadingHistory}>
            <FiRefreshCw size={16} />
            <span>{t('nursingAssessment.reload')}</span>
          </button>
          <button
            type="submit"
            style={styles.primaryButton}
            disabled={!idAtencion || loading}
          >
            <FiSave size={18} />
            <span>{loading ? t('nursingAssessment.saving') : t('nursingAssessment.save')}</span>
          </button>
        </div>
        </form>
      </NursingFormCard>

      <NursingHistoryCard theme="assessment" title={t('nursingAssessment.history')} count={history.length}>


          {loadingHistory ? (
            <div className="nursing-history-status">{t('nursingAssessment.loading')}</div>
          ) : history.length === 0 ? (
            <div className="nursing-history-status">{t('nursingAssessment.noRecords')}</div>
          ) : (
            history.map((item, index) => {
              const assessment = item.valoracion || item;
              return (
              <article
                key={item.id_valoracion || `${item.fecha_registro || 'va'}-${index}`}
                style={styles.historyItem}
              >
                <div style={styles.historyDate}>
                  {formatRegionalDate(item.fecha_registro, i18n.language, 'dateTime')}
                </div>
                <div style={styles.historyGrid}>
                  <div style={styles.metricCard}>
                    <span style={styles.metricLabel}>{t('nursingAssessment.generalStateLabel')}</span>
                    <strong>{assessment.estado_general || t('nursingAssessment.notSpecified')}</strong>
                  </div>
                  <div style={styles.metricCard}>
                    <span style={styles.metricLabel}>{t('nursingAssessment.painLabel')}</span>
                    <strong>{assessment.dolor || t('nursingAssessment.notSpecified')}</strong>
                  </div>
                  <div style={styles.metricCard}>
                    <span style={styles.metricLabel}>{t('nursingAssessment.mobilityLabel')}</span>
                    <strong>{assessment.movilidad || t('nursingAssessment.notSpecified')}</strong>
                  </div>
                  <div style={styles.metricCard}>
                    <span style={styles.metricLabel}>{t('nursingAssessment.fallRiskLabel')}</span>
                    <strong>{assessment.riesgo_caidas || t('nursingAssessment.notSpecified')}</strong>
                  </div>
                  <div style={styles.metricCard}>
                    <span style={styles.metricLabel}>{t('nursingAssessment.uprRiskLabel')}</span>
                    <strong>{assessment.riesgo_upp || t('nursingAssessment.notSpecified')}</strong>
                  </div>
                </div>
                <p style={styles.historyText}>
                  <strong>{t('nursingAssessment.observationsLabel')}</strong>{' '}
                  {assessment.observaciones || t('nursingAssessment.noObservations')}
                </p>
              </article>
              );
            })
          )}

      </NursingHistoryCard>

      <footer style={styles.footer}>
        <FiShield size={14} />
        <span>{t('nursingAssessment.footer')}</span>
      </footer>
    </div>
  );
}

const styles = {
  page: {
    minHeight: '100%',
    padding: '24px',
    background: 'linear-gradient(180deg, #f8fafc 0%, #eef2ff 100%)',
    boxSizing: 'border-box',
  },
  header: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 16,
    padding: '20px 24px',
    borderRadius: 20,
    background: 'linear-gradient(135deg, #2563eb 0%, #7c3aed 100%)',
    color: '#fff',
    boxShadow: '0 18px 50px rgba(79, 70, 229, 0.22)',
  },
  headerButton: {
    width: 44,
    height: 44,
    border: '1px solid rgba(255,255,255,0.25)',
    borderRadius: 12,
    background: 'rgba(255,255,255,0.12)',
    color: '#fff',
    display: 'grid',
    placeItems: 'center',
    cursor: 'pointer',
    flexShrink: 0,
  },
  headerEyebrow: {
    fontSize: 12,
    letterSpacing: '0.18em',
    textTransform: 'uppercase',
    opacity: 0.85,
    marginBottom: 4,
  },
  headerTitle: {
    margin: 0,
    fontSize: 26,
    fontWeight: 800,
    lineHeight: 1.2,
  },
  headerSpacer: { width: 44, height: 44, flexShrink: 0 },
  errorCard: {
    marginTop: 14,
    padding: '12px 16px',
    borderRadius: 12,
    background: '#fef2f2',
    border: '1px solid #fecaca',
    color: '#991b1b',
    fontSize: 14,
  },
  formGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
    gap: 14,
  },
  fieldGroup: {
    display: 'flex',
    flexDirection: 'column',
    gap: 6,
  },
  fieldLabel: {
    fontSize: 13,
    fontWeight: 600,
    color: '#475569',
  },
  fieldInput: {
    border: '1px solid #cbd5e1',
    borderRadius: 14,
    padding: '11px 12px',
    fontSize: 14,
    width: '100%',
    boxSizing: 'border-box',
    background: '#fff',
  },
  textArea: {
    width: '100%',
    border: '1px solid #cbd5e1',
    borderRadius: 14,
    padding: 12,
    fontSize: 14,
    resize: 'vertical',
    boxSizing: 'border-box',
    background: '#fff',
    fontFamily: 'inherit',
  },
  cardFooter: {
    marginTop: 18,
    display: 'flex',
    justifyContent: 'space-between',
    flexWrap: 'wrap',
    gap: 10,
  },
  secondaryButton: {
    display: 'inline-flex',
    alignItems: 'center',
    gap: 8,
    border: '1px solid #cbd5e1',
    borderRadius: 14,
    padding: '11px 16px',
    background: '#f8fafc',
    color: '#334155',
    cursor: 'pointer',
    fontSize: 14,
    fontWeight: 600,
  },
  primaryButton: {
    display: 'inline-flex',
    alignItems: 'center',
    gap: 8,
    border: 'none',
    borderRadius: 10,
    padding: '11px 18px',
    background: '#16a34a',
    color: '#fff',
    cursor: 'pointer',
    fontSize: 14,
    fontWeight: 700,
    boxShadow: '0 8px 20px rgba(37, 99, 235, 0.25)',
  },
  historyItem: {
    marginTop: 12,
    border: '1px solid #e2e8f0',
    borderRadius: 14,
    padding: 14,
    background: '#fafbff',
  },
  historyDate: {
    fontSize: 13,
    color: '#475569',
    marginBottom: 10,
    fontWeight: 600,
  },
  historyGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))',
    gap: 8,
  },
  metricCard: {
    background: '#fff',
    border: '1px solid #e2e8f0',
    borderRadius: 10,
    padding: '8px 10px',
  },
  metricLabel: {
    display: 'block',
    fontSize: 11,
    color: '#64748b',
    marginBottom: 2,
  },
  historyText: {
    margin: '12px 0 0',
    fontSize: 14,
    color: '#1e293b',
    lineHeight: 1.45,
  },
  footer: {
    marginTop: 20,
    display: 'flex',
    alignItems: 'center',
    gap: 8,
    color: '#64748b',
    fontSize: 12,
  },
};
