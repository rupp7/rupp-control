import { ChartNoAxesCombined, ListChecks, MapPinned } from "lucide-react";
import type { MarketOpportunity, TrendItem } from "../../types/mission";

interface MarketTrendsPanelProps {
  trends: TrendItem[];
  opportunities: MarketOpportunity[];
  onRunTrendScan: () => void;
  onGenerateMissions: () => void;
  onRunScout: () => void;
}

export function MarketTrendsPanel({
  trends,
  opportunities,
  onRunTrendScan,
  onGenerateMissions,
  onRunScout,
}: MarketTrendsPanelProps) {
  return (
    <section className="panel trends-panel">
      <div className="section-heading trends-heading">
        <div>
          <span className="eyebrow">Research Only</span>
          <h2>Market Trends Agent</h2>
        </div>
        <div className="business-actions">
          <button className="primary-button" onClick={onRunTrendScan} type="button">
            <ChartNoAxesCombined size={15} />
            Run Market Trends Scan
          </button>
          <button className="secondary-button" onClick={onGenerateMissions} type="button">
            <ListChecks size={15} />
            Generate Missions
          </button>
          <button className="secondary-button" onClick={onRunScout} type="button">
            <MapPinned size={15} />
            Run Scout
          </button>
        </div>
      </div>
      <p className="business-guardrail">
        Data may be RSS-backed or deterministic fallback. This phase is research-only and draft-only.
      </p>
      <div className="trends-layout">
        <div className="trend-column">
          <span className="eyebrow">Trend Items</span>
          {trends.length === 0 ? (
            <div className="empty-state">No trend scan loaded. Backend can be offline without breaking the app.</div>
          ) : (
            trends.map((trend) => (
              <article className="trend-card" key={trend.id}>
                <h3>{trend.title}</h3>
                <p>{trend.summary}</p>
                <span>{trend.sourceName} / {trend.rawCategory}</span>
              </article>
            ))
          )}
        </div>
        <div className="trend-column">
          <span className="eyebrow">Market Opportunities</span>
          {opportunities.length === 0 ? (
            <div className="empty-state">No opportunities classified yet.</div>
          ) : (
            opportunities.map((opportunity) => (
              <article className="opportunity-card" key={opportunity.id}>
                <div className="card-title-row">
                  <h3>{opportunity.category}</h3>
                  <span className="lead-score">{opportunity.score}</span>
                </div>
                <p>{opportunity.whyItMatters}</p>
                <div className="lead-meta-grid">
                  <span>Profit: {opportunity.likelyProfit}</span>
                  <span>Practical: {opportunity.practicality}</span>
                  <span>Difficulty: {opportunity.executionDifficulty}</span>
                  <span>Risk: {opportunity.risk}</span>
                </div>
                <div className="assessment-tags">
                  {opportunity.recommendedBusinessTypes.map((businessType) => (
                    <span key={businessType}>{businessType}</span>
                  ))}
                </div>
              </article>
            ))
          )}
        </div>
      </div>
    </section>
  );
}
