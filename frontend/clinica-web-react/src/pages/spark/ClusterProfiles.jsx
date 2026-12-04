import { useTranslation } from 'react-i18next';
import { formatRegionalNumber } from '../../i18n/regional';

const measures = ['fc', 'fr', 'temp', 'spo2'];

function comparisonFor(groups, measure) {
  const observations = groups.filter(({ count, means }) =>
    count > 0 && Number.isFinite(means?.[measure]));
  const total = observations.reduce((sum, group) => sum + group.count, 0);
  if (!total) return null;

  const mean = observations.reduce((sum, group) => sum + group.count * group.means[measure], 0) / total;
  const values = observations.map(group => group.means[measure]);
  return { mean, spread: Math.max(...values) - Math.min(...values) };
}

export function ClusterProfiles({ data }) {
  const { t, i18n } = useTranslation();
  const groups = data.clusters ?? [];
  if (!groups.length) return null;

  const references = measures.map(measure => [measure, comparisonFor(groups, measure)]);
  const number = value => formatRegionalNumber(value, i18n.language, { maximumFractionDigits: 2 });
  const label = measure => t(`analysisDashboard.labels.${measure}`);

  return <div className="analysis-group-notes">
    {groups.map(group => {
      const profiles = references.flatMap(([measure, reference]) => {
        const value = group.means?.[measure];
        if (!reference || !Number.isFinite(value)) return [];
        const difference = value - reference.mean;
        return [{ measure, value, mean: reference.mean, difference,
          relativeDistance: reference.spread ? Math.abs(difference) / reference.spread : 0 }];
      });
      const distinctive = profiles.reduce((best, current) =>
        current.relativeDistance > (best?.relativeDistance ?? 0) + 1e-9 ? current : best, null);
      const direction = distinctive?.difference > 0 ? 'above' : 'below';
      const title = distinctive
        ? t(`analysisTools.insights.profileTitle_${direction}`, { measure: label(distinctive.measure) })
        : t('analysisTools.insights.profileTitle_neutral');

      return <article key={group.cluster}>
        <h3>{t('analysisDashboard.group')} {group.cluster + 1} · {title}</h3>
        <p>{number(group.count)} {t('analysisDashboard.units.observations')}</p>
        {distinctive && <p>{t('analysisTools.insights.profileComparison', {
          measure: label(distinctive.measure),
          group: number(distinctive.value),
          overall: number(distinctive.mean),
          unit: t(`analysisDashboard.units.${distinctive.measure}`),
        })}</p>}
        <p>{t('analysisTools.insights.groupMeaning')}</p>
        <ul>{profiles.map(({ measure, value }) => <li key={measure}>
          {label(measure)}: <strong>{number(value)} {t(`analysisDashboard.units.${measure}`)}</strong>
        </li>)}</ul>
      </article>;
    })}
  </div>;
}
