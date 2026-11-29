import useAnalysisResource from '../../hooks/useAnalysisResource';
import MedicalConnectionStatus from '../../components/MedicalConnectionStatus';
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { FiActivity, FiBarChart2, FiGitBranch, FiTrendingUp } from 'react-icons/fi';
import { sparkService } from '../../services/sparkService';
import './Spark.css';

export default function SparkDashboard() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [overview, setOverview] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const resource = useAnalysisResource('overview');
  const cards = [
    ['analytics', FiBarChart2, '/admin/spark/analytics'],
    ['met', FiTrendingUp, '/admin/spark/met'],
    ['clinical', FiActivity, '/admin/spark/clinical'],
    ['unsupervised', FiGitBranch, '/admin/spark/unsupervised'],
  ];

  const loadOverview = async () => {
    setLoading(true); setError(false);
    const result = await resource.load(() => sparkService.getOverview(), value => { setOverview(value); setLoading(false); },
      value => ['analytics', 'met', 'clinical', 'unsupervised'].every(kind => typeof value?.[kind]?.available === 'boolean' && typeof value[kind]?.status?.running === 'boolean'));
    if (!resource.current() || result.stale) return;
    if (result.denied) setOverview({});
    setError(Boolean(result.error && !result.data)); setLoading(false);
  };
  useEffect(() => { loadOverview(); }, []);
  if (resource.connection.denied) return <main className="spark-page"><MedicalConnectionStatus {...resource.connection} /></main>;

  return (
    <main className="spark-page">
      <header className="spark-header">
        <span>{t('spark.eyebrow')}</span>
        <h1>{t('spark.title')}</h1>
        <p>{t('spark.description')}</p>
      </header>
      {resource.connection.status !== 'error' && <MedicalConnectionStatus {...resource.connection} />}
      {loading && <div className="spark-state" role="status"><h2>{t('spark.states.loading.title')}</h2><p>{t('spark.states.loading.hint')}</p></div>}
      {error && <div className="spark-state spark-state-error" role="alert"><h2>{t('spark.states.offline.title')}</h2><p>{t('spark.states.offline.hint')}</p><button onClick={loadOverview}>{t('common.retry')}</button></div>}
      <section className="spark-cards">
        {cards.map(([type, CardIcon, path]) => (
          <button className="spark-module-card" key={type} onClick={() => navigate(path)}>
            <CardIcon size={30} />
            <h2>{t(`spark.types.${type}.title`)}</h2>
            <p>{t(`spark.types.${type}.description`)}</p>
            <span className={overview[type]?.available ? 'spark-ready' : 'spark-pending'}>
              {overview[type]?.available ? t('spark.resultsReady') : t('spark.noResults')}
            </span>
          </button>
        ))}
      </section>
    </main>
  );
}
