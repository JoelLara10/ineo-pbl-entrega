import MedicalRefreshButton from '../../components/MedicalRefreshButton';
import useMedicalRequests from '../../hooks/useMedicalRequests';
import MedicalConnectionStatus from '../../components/MedicalConnectionStatus';
import { formatRegionalDate } from '../../i18n/regional';
import { useEffect, useMemo, useState, useRef } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { FiActivity, FiArrowLeft, FiDownload, FiFileText, FiPrinter, FiShield, FiUser } from 'react-icons/fi';
import { MdOutlineScreenshotMonitor } from 'react-icons/md';
import { usePatient } from '../../context/PatientContext';
import api from '../../services/api';
import { useTranslation } from 'react-i18next';


const PAGE_SIZE = 5;

function getPatientName(paciente) {
  if (!paciente) return 'Paciente';
  return [paciente.papell, paciente.sapell, paciente.nom_pac].filter(Boolean).join(' ') || 'Paciente';
}

function StudyResultsScreen() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const { selectedPatient } = usePatient();
  const idAtencion = selectedPatient?.id_atencion || location.state?.id_atencion;
  const idExp = selectedPatient?.Id_exp || location.state?.Id_exp;
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState('');
  const { connection, load, current, sending } = useMedicalRequests(`${idAtencion}_${idExp}`);
  const dirty = useRef(false);
  const [patient, setPatient] = useState(null);
  const [labResults, setLabResults] = useState([]);
  const [imagingResults, setImagingResults] = useState([]);
  const [selectedExam, setSelectedExam] = useState(null);
  const [labPage, setLabPage] = useState(1);
  const [imagingPage, setImagingPage] = useState(1);
  const [openingAttachment, setOpeningAttachment] = useState(false);
  const [attachmentError, setAttachmentError] = useState('');

  const patientLabel = useMemo(() => `Exp: ${idExp || 'N/A'} | Atención: ${idAtencion || 'N/A'}`, [idAtencion, idExp]);

  const reloadData = async () => {
    if (!/^[1-9]\d*$/.test(String(idAtencion)) || !/^[1-9]\d*$/.test(String(idExp))) {setErrorMessage('Selecciona un paciente válido.'); setLoading(false); return;}
    setLoading(true);
    const resources = [[`/paciente/${idAtencion}/${idExp}`, data => setPatient(data.paciente), 'object'], [`/exams/patient/${idAtencion}?type=LABORATORIO`, setLabResults, 'array'], [`/exams/patient/${idAtencion}?type=GABINETE`, setImagingResults, 'array']];
    const available = new Set();
    await Promise.all(resources.map(([url, apply, shape]) => load(url, data => {
      apply(data); available.add(url);
      if (available.size === resources.length) setLoading(false);
    }, shape)));
    if (current()) setLoading(false);
  };
  useEffect(() => {reloadData();},[idAtencion,idExp]);


  useEffect(() => {
    setLabPage(1);
    setImagingPage(1);
    setSelectedExam(null);
  }, [idAtencion, idExp]);

  useEffect(() => {
    setLabPage((page) => Math.min(page, Math.max(1, Math.ceil(labResults.length / PAGE_SIZE))));
  }, [labResults.length]);

  useEffect(() => {
    setImagingPage((page) => Math.min(page, Math.max(1, Math.ceil(imagingResults.length / PAGE_SIZE))));
  }, [imagingResults.length]);

  const openAttachment = async (item) => {
    const firstDetail = (Array.isArray(item.detalles) ? item.detalles : [])
      .find((detail) => detail.archivo_resultado);
    const storedPath = firstDetail?.archivo_resultado;
    const filePath = Array.isArray(storedPath)
      ? storedPath[0]
      : String(storedPath || '').split(',')[0].trim();

    if (!filePath) {
      setAttachmentError('Este resultado no tiene un archivo adjunto.');
      return;
    }

    setAttachmentError('');
    if (/^https?:\/\//i.test(filePath)) {
      window.open(filePath, '_blank', 'noopener,noreferrer');
      return;
    }

    const popup = window.open('about:blank', '_blank');
    if (popup) popup.opener = null;
    setOpeningAttachment(true);
    try {
      const response = await api.get(`/exams/${item.id_examen}/results/file`, {
        params: { filename: filePath },
        responseType: 'blob',
      });
      const objectUrl = URL.createObjectURL(response.data);
      if (popup && !popup.closed) {
        popup.location.href = objectUrl;
      } else {
        const link = document.createElement('a');
        link.href = objectUrl;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.click();
      }
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 60_000);
    } catch (error) {
      if (popup && !popup.closed) popup.close();
      console.error('Error opening study attachment:', error);
      setAttachmentError(error.response?.data?.error || 'No se pudo abrir el archivo adjunto.');
    } finally {
      setOpeningAttachment(false);
    }
  };

  const sections = [
    { key: 'lab', title: t('studyResults.labResults'), icon: FiActivity, color: '#0ea5e9', items: labResults, page: labPage, setPage: setLabPage },
    { key: 'imaging', title: t('studyResults.imagingResults'), icon: MdOutlineScreenshotMonitor, color: '#f59e0b', items: imagingResults, page: imagingPage, setPage: setImagingPage },
  ];

  const renderResultCard = (item, color) => {
    const details = Array.isArray(item.detalles) ? item.detalles : [];
    const hasAttachment = details.some((detail) => detail.archivo_resultado);

    return (
      <article key={`${item.id_examen || item.fecha || 'exam'}_${item.tipo || 'tipo'}`} style={styles.resultCard}>
        <div style={styles.resultHeader}>
          <div>
            <div style={{ ...styles.resultDateBadge, backgroundColor: color }}>{formatRegionalDate(item.fecha, i18n.language, 'short')}</div>
          </div>
          <div style={styles.resultHeaderContent}>
            <strong style={styles.resultDate}>{formatRegionalDate(item.fecha, i18n.language, 'longDateTime')}</strong>
            <span style={styles.resultMeta}>{t('studyResults.doctor')} {item.medico || t('studyResults.notSpecified')}</span>
          </div>
          <span style={{ ...styles.statusPill, backgroundColor: item.estado === 'REALIZADO' ? '#dcfce7' : '#fef3c7', color: item.estado === 'REALIZADO' ? '#166534' : '#92400e' }}>{item.estado || 'PENDIENTE'}</span>
        </div>

        <div style={styles.detailGrid}>
          {details.map((detail, index) => (
            <div key={`${detail.nombre || 'detalle'}-${index}`} style={styles.detailItem}>
              <div style={styles.detailTitleRow}>
                <strong style={styles.detailTitle}>{detail.nombre || 'Estudio'}</strong>
                <span style={{ ...styles.detailStatus, color: detail.estado === 'REALIZADO' ? '#16a34a' : '#d97706' }}>{detail.estado || 'PENDIENTE'}</span>
              </div>
              {detail.resultado ? <p style={styles.detailText}>{detail.resultado}</p> : <p style={styles.detailMuted}>{t('studyResults.noResultCaptured')}</p>}
            </div>
          ))}
        </div>

        {item.observaciones ? <p style={styles.observations}>{item.observaciones}</p> : null}

        <div style={styles.resultActions}>
          <button type="button" style={styles.secondaryButton} onClick={() => setSelectedExam(item)}><FiFileText size={16} /> {t('studyResults.viewDetail')}</button>
          {hasAttachment ? <button type="button" style={styles.primaryButton} disabled={openingAttachment} onClick={() => openAttachment(item)}><FiDownload size={16} /> {openingAttachment ? 'Abriendo…' : t('studyResults.openAttachment')}</button> : null}
        </div>
      </article>
    );
  };

  if (connection.denied) return <MedicalConnectionStatus {...connection} />;

  return (
    <div style={styles.page}>
      <div style={styles.header}>
        <button type="button" onClick={() => navigate(-1)} style={styles.headerButton}><FiArrowLeft size={20} /></button>
        <div>
          <div style={styles.headerEyebrow}>MÉDICO</div>
          <h1 style={styles.headerTitle}>{t('studyResults.title')}</h1>
        </div>
        <MedicalRefreshButton onClick={reloadData} disabled={loading} />
      </div>

      <MedicalConnectionStatus status={connection.status} message={connection.message} />
      <section style={styles.patientCard}>
        <div style={styles.patientAvatar}><FiUser size={30} color="#fff" /></div>
        <div>
          <h2 style={styles.patientName}>{getPatientName(patient)}</h2>
          <p style={styles.patientMeta}>{patientLabel}</p>
        </div>
      </section>

      <section style={styles.shortcutCard}>
        <button type="button" style={styles.shortcutButton} onClick={() => navigate('/medico/lab-exams', { state: { id_atencion: idAtencion, Id_exp: idExp } })}>{t('studyResults.requestLab')}</button>
        <button type="button" style={styles.shortcutButton} onClick={() => navigate('/medico/imaging-exams', { state: { id_atencion: idAtencion, Id_exp: idExp } })}>{t('studyResults.requestImaging')}</button>
        <button type="button" style={styles.shortcutButtonPrimary} onClick={() => navigate('/medico/imprimir', { state: { id_atencion: idAtencion, Id_exp: idExp } })}><FiPrinter size={16} /> {t('studyResults.printDocs')}</button>
      </section>

      {attachmentError ? <div style={styles.errorCard} role="alert">{attachmentError}</div> : null}

      {loading ? <div style={styles.loadingCard}>{t('studyResults.loading')}</div> : errorMessage ? <div style={styles.errorCard}>{errorMessage}</div> : (
        <>
          {sections.map((section) => {
            const SectionIcon = section.icon;
            return (
              <section key={section.key} style={styles.sectionCard}>
                <div style={{ ...styles.sectionHeader, background: `linear-gradient(135deg, ${section.color} 0%, ${section.color}cc 100%)` }}>
                  <SectionIcon size={20} />
                  <strong>{section.title}</strong>
                  <span style={styles.sectionCount}>{section.items.length} registros</span>
                </div>
                <div style={styles.sectionBody}>
                  {section.items.length === 0 ? <div style={styles.statusBox}>{t('studyResults.noResults')}</div> : (
                    <>
                      {section.items.slice((section.page - 1) * PAGE_SIZE, section.page * PAGE_SIZE).map((item) => renderResultCard(item, section.color))}
                      {section.items.length > PAGE_SIZE ? (
                        <div style={styles.pagination} aria-label={section.title}>
                          <button type="button" style={styles.pageButton} disabled={section.page <= 1} onClick={() => section.setPage((page) => Math.max(1, page - 1))}>Anterior</button>
                          <span style={styles.pageLabel}>Página {section.page} de {Math.ceil(section.items.length / PAGE_SIZE)}</span>
                          <button type="button" style={styles.pageButton} disabled={section.page >= Math.ceil(section.items.length / PAGE_SIZE)} onClick={() => section.setPage((page) => Math.min(Math.ceil(section.items.length / PAGE_SIZE), page + 1))}>Siguiente</button>
                        </div>
                      ) : null}
                    </>
                  )}
                </div>
              </section>
            );
          })}

          {selectedExam ? (
            <section style={styles.detailPanel}>
              <div style={styles.detailPanelHeader}>
                <strong>{t('studyResults.detailTitle')}</strong>
                <button type="button" style={styles.linkButton} onClick={() => setSelectedExam(null)}>{t('studyResults.close')}</button>
              </div>
              <div style={styles.detailPanelBody}>
                <div style={styles.detailPanelMeta}><span>{t('studyResults.date')}</span><strong>{formatRegionalDate(selectedExam.fecha, i18n.language, 'dateTime')}</strong></div>
                <div style={styles.detailPanelMeta}><span>{t('studyResults.physician')}</span><strong>{selectedExam.medico || t('studyResults.notSpecified')}</strong></div>
                <div style={styles.detailPanelMeta}><span>{t('studyResults.observations')}</span><strong>{selectedExam.observaciones || t('studyResults.noObservations')}</strong></div>
                <div style={styles.detailResultsList}>
                  {(selectedExam.detalles || []).map((detail, index) => (
                    <div key={`${detail.nombre || 'detail'}-${index}`} style={styles.detailResultCard}>
                      <strong style={styles.detailResultTitle}>{detail.nombre || 'Estudio'}</strong>
                      <p style={styles.detailResultText}>{detail.resultado || t('studyResults.noResultCaptured')}</p>
                    </div>
                  ))}
                </div>
              </div>
            </section>
          ) : null}
        </>
      )}

      <footer style={styles.footer}><FiShield size={14} /><span>{t('studyResults.footer')}</span></footer>
    </div>
  );
}

const styles = {
  page: { minHeight: '100%', padding: '24px', background: 'linear-gradient(180deg, #faf5ff 0%, #ede9fe 100%)' },
  header: { display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '16px', padding: '20px 24px', borderRadius: '22px', background: 'linear-gradient(135deg, #7c3aed 0%, #4f46e5 100%)', color: '#fff', boxShadow: '0 18px 50px rgba(99, 102, 241, 0.22)' },
  headerButton: { width: '44px', height: '44px', border: '1px solid rgba(255,255,255,0.24)', borderRadius: '12px', background: 'rgba(255,255,255,0.12)', color: '#fff', display: 'grid', placeItems: 'center' },
  headerEyebrow: { fontSize: '12px', textTransform: 'uppercase', letterSpacing: '0.18em', opacity: 0.8, marginBottom: '4px' },
  headerTitle: { margin: 0, fontSize: '28px', fontWeight: 800 },
  headerSpacer: { width: '44px', height: '44px' },
  patientCard: { marginTop: '20px', padding: '18px 20px', borderRadius: '20px', backgroundColor: '#fff', display: 'flex', alignItems: 'center', gap: '16px', boxShadow: '0 12px 32px rgba(15, 23, 42, 0.08)', borderLeft: '5px solid #7c3aed' },
  patientAvatar: { width: '56px', height: '56px', borderRadius: '16px', backgroundColor: '#7c3aed', display: 'grid', placeItems: 'center' },
  patientName: { margin: 0, color: '#0f172a', fontSize: '18px' },
  patientMeta: { margin: '6px 0 0', color: '#64748b' },
  shortcutCard: { marginTop: '18px', display: 'flex', gap: '12px', flexWrap: 'wrap' },
  shortcutButton: { padding: '12px 18px', borderRadius: '14px', border: '1px solid #c4b5fd', backgroundColor: '#fff', color: '#5b21b6', fontWeight: 700 },
  shortcutButtonPrimary: { display: 'flex', alignItems: 'center', gap: '8px', padding: '12px 18px', borderRadius: '14px', border: 'none', backgroundColor: '#4f46e5', color: '#fff', fontWeight: 700 },
  loadingCard: { marginTop: '18px', padding: '30px', borderRadius: '20px', backgroundColor: '#fff', textAlign: 'center', boxShadow: '0 14px 36px rgba(15, 23, 42, 0.08)' },
  errorCard: { marginTop: '18px', padding: '16px', borderRadius: '16px', backgroundColor: '#fff7ed', border: '1px solid #fdba74', color: '#9a3412' },
  sectionCard: { marginTop: '18px', borderRadius: '24px', overflow: 'hidden', backgroundColor: '#fff', boxShadow: '0 14px 36px rgba(15, 23, 42, 0.08)' },
  sectionHeader: { display: 'flex', alignItems: 'center', gap: '10px', padding: '18px 22px', color: '#fff' },
  sectionCount: { marginLeft: 'auto', padding: '4px 10px', borderRadius: '999px', backgroundColor: 'rgba(255,255,255,0.18)', fontSize: '12px' },
  sectionBody: { padding: '18px' },
  pagination: { display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '14px', flexWrap: 'wrap', padding: '10px 0 2px' },
  pageButton: { padding: '9px 14px', borderRadius: '10px', border: '1px solid #c4b5fd', backgroundColor: '#fff', color: '#5b21b6', fontWeight: 700 },
  pageLabel: { color: '#475569', fontSize: '14px' },
  statusBox: { padding: '28px', borderRadius: '18px', textAlign: 'center', backgroundColor: '#f8fafc', color: '#64748b' },
  resultCard: { padding: '18px', borderRadius: '18px', border: '1px solid #e9d5ff', backgroundColor: '#faf5ff', marginBottom: '14px' },
  resultHeader: { display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '14px', flexWrap: 'wrap' },
  resultDateBadge: { minWidth: '58px', padding: '12px 10px', borderRadius: '14px', color: '#fff', fontWeight: 800, textAlign: 'center' },
  resultHeaderContent: { flex: 1, minWidth: '220px' },
  resultDate: { color: '#1e1b4b' },
  resultMeta: { display: 'block', marginTop: '4px', color: '#64748b', fontSize: '13px' },
  statusPill: { padding: '6px 10px', borderRadius: '999px', fontWeight: 700, fontSize: '12px' },
  detailGrid: { display: 'grid', gap: '10px', marginBottom: '12px' },
  detailItem: { padding: '14px', borderRadius: '14px', backgroundColor: '#fff', border: '1px solid #ede9fe' },
  detailTitleRow: { display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px', marginBottom: '8px', flexWrap: 'wrap' },
  detailTitle: { color: '#312e81' },
  detailStatus: { fontWeight: 700, fontSize: '12px' },
  detailText: { margin: 0, color: '#334155', lineHeight: 1.5 },
  detailMuted: { margin: 0, color: '#94a3b8' },
  observations: { margin: '0 0 12px', color: '#475569', lineHeight: 1.5 },
  resultActions: { display: 'flex', gap: '10px', flexWrap: 'wrap' },
  secondaryButton: { display: 'flex', alignItems: 'center', gap: '8px', padding: '10px 14px', borderRadius: '12px', border: '1px solid #c4b5fd', backgroundColor: '#fff', color: '#5b21b6', fontWeight: 700 },
  primaryButton: { display: 'flex', alignItems: 'center', gap: '8px', padding: '10px 14px', borderRadius: '12px', border: 'none', backgroundColor: '#4f46e5', color: '#fff', fontWeight: 700 },
  detailPanel: { marginTop: '18px', borderRadius: '24px', overflow: 'hidden', backgroundColor: '#fff', boxShadow: '0 14px 36px rgba(15, 23, 42, 0.08)' },
  detailPanelHeader: { display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px', padding: '18px 22px', backgroundColor: '#ede9fe', color: '#312e81' },
  linkButton: { border: 'none', background: 'transparent', color: '#4f46e5', fontWeight: 700 },
  detailPanelBody: { padding: '20px' },
  detailPanelMeta: { display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px', padding: '12px 0', borderBottom: '1px solid #e2e8f0', color: '#475569' },
  detailResultsList: { display: 'grid', gap: '12px', marginTop: '18px' },
  detailResultCard: { padding: '14px', borderRadius: '14px', backgroundColor: '#f8fafc', border: '1px solid #e2e8f0' },
  detailResultTitle: { color: '#0f172a' },
  detailResultText: { margin: '8px 0 0', color: '#475569', lineHeight: 1.5 },
  footer: { marginTop: '26px', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px', color: '#5b21b6', fontSize: '13px' },
};

export default function MedicalPatientScreen() {const {selectedPatient}=usePatient();const location=useLocation();return <StudyResultsScreen key={`${selectedPatient?.id_atencion || location.state?.id_atencion}_${selectedPatient?.Id_exp || location.state?.Id_exp}`} />;}
