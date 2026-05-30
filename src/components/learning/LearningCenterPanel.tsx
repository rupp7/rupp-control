import { Brain, RefreshCw, SlidersHorizontal } from "lucide-react";
import type {
  AgentFeedback,
  AgentPerformanceSummary,
  LeadFeedback,
  LearningInsight,
  MissionFeedback,
  RecommendationFeedback,
  RouteFeedback,
  ScoringAdjustment,
} from "../../types/mission";

interface LearningCenterPanelProps {
  insights: LearningInsight[];
  scoringAdjustments: ScoringAdjustment[];
  performance: AgentPerformanceSummary[];
  agentFeedback: AgentFeedback[];
  missionFeedback: MissionFeedback[];
  leadFeedback: LeadFeedback[];
  recommendationFeedback: RecommendationFeedback[];
  routeFeedback: RouteFeedback[];
  onGenerateInsights: () => void;
  onRecalculateScoring: () => void;
  onRecalculatePerformance: () => void;
}

export function LearningCenterPanel({
  insights,
  scoringAdjustments,
  performance,
  agentFeedback,
  missionFeedback,
  leadFeedback,
  recommendationFeedback,
  routeFeedback,
  onGenerateInsights,
  onRecalculateScoring,
  onRecalculatePerformance,
}: LearningCenterPanelProps) {
  const recentCount = agentFeedback.length + missionFeedback.length + leadFeedback.length + recommendationFeedback.length + routeFeedback.length;

  return (
    <section className="panel learning-panel">
      <div className="section-heading learning-heading">
        <div>
          <span className="eyebrow">v0.6</span>
          <h2>Learning Center</h2>
        </div>
        <Brain size={18} />
      </div>
      <div className="autonomous-actions">
        <button className="primary-button" onClick={onGenerateInsights} type="button"><Brain size={15} />Generate Learning Insights</button>
        <button className="secondary-button" onClick={onRecalculateScoring} type="button"><SlidersHorizontal size={15} />Recalculate Scoring</button>
        <button className="secondary-button" onClick={onRecalculatePerformance} type="button"><RefreshCw size={15} />Recalculate Performance</button>
      </div>
      <div className="runtime-grid">
        <section className="mini-panel runtime-section">
          <h3>Learning Insights</h3>
          {insights.slice(0, 8).map((insight) => (
            <article className="compact-record" key={insight.id}>
              <strong>{insight.title}</strong>
              <p>{insight.insight}</p>
              <p>{insight.recommendedAction}</p>
              <div className="lead-meta-grid">
                <span>Confidence: {insight.confidence}</span>
                <span>Impact: {insight.impactScore}</span>
                <span>Source: {insight.sourceType.replace("_", " ")}</span>
              </div>
            </article>
          ))}
          {insights.length === 0 && <p className="meta-line">No generated insights yet.</p>}
        </section>
        <section className="mini-panel runtime-section">
          <h3>Scoring Adjustments</h3>
          {scoringAdjustments.slice(0, 8).map((adjustment) => (
            <article className="compact-record" key={adjustment.id}>
              <strong>{adjustment.factorName}: {adjustment.adjustmentValue > 0 ? "+" : ""}{adjustment.adjustmentValue}</strong>
              <p>{adjustment.reason}</p>
              <div className="lead-meta-grid">
                <span>City: {adjustment.city ?? "any"}</span>
                <span>Category: {adjustment.category ?? "any"}</span>
                <span>{adjustment.active ? "active" : "inactive"}</span>
              </div>
            </article>
          ))}
        </section>
        <section className="mini-panel runtime-section">
          <h3>Agent Performance</h3>
          {performance.slice(0, 8).map((summary) => (
            <article className="compact-record" key={summary.id}>
              <strong>{summary.agentName}</strong>
              <p>Quality {summary.averageQualityScore}/100. Useful {summary.usefulFeedbackCount}, negative {summary.negativeFeedbackCount}.</p>
              <p>{summary.recommendedChanges.join(" ")}</p>
            </article>
          ))}
        </section>
        <section className="mini-panel runtime-section">
          <h3>Recent Feedback</h3>
          <p className="meta-line">{recentCount} total feedback records</p>
          {leadFeedback.slice(0, 4).map((feedback) => (
            <article className="compact-record" key={feedback.id}>
              <strong>Lead: {feedback.feedbackType.replace(/_/g, " ")}</strong>
              <p>{feedback.notes ?? "No note."}</p>
            </article>
          ))}
          {routeFeedback.slice(0, 4).map((feedback) => (
            <article className="compact-record" key={feedback.id}>
              <strong>Route: {feedback.rating.replace(/_/g, " ")}</strong>
              <p>{feedback.agentName} / {feedback.selectedProvider} / {feedback.selectedModel}</p>
            </article>
          ))}
        </section>
      </div>
    </section>
  );
}
