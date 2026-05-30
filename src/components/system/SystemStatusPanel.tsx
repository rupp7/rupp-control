import { Server } from "lucide-react";
import type { ServiceConnectionStatus, ServiceHealth } from "../../services";

function formatStatus(status: ServiceConnectionStatus): string {
  return status.replace("_", " ");
}

interface SystemStatusPanelProps {
  serviceHealth: ServiceHealth[];
}

export function SystemStatusPanel({ serviceHealth }: SystemStatusPanelProps) {
  return (
    <section className="panel system-panel">
      <div className="section-heading">
        <span className="eyebrow">Stack</span>
        <h2>System Status</h2>
      </div>
      <div className="status-list">
        <div className="status-row">
          <span>
            <Server size={14} />
            App mode
          </span>
          <strong>Local Desktop</strong>
        </div>
        {serviceHealth.map((service) => (
          <div className="status-row" key={service.id} title={service.detail}>
            <span>
              <Server size={14} />
              {service.label}
            </span>
            <strong className={`service-status service-status-${service.status}`}>
              {formatStatus(service.status)}
            </strong>
          </div>
        ))}
        <div className="status-row">
          <span>
            <Server size={14} />
            Trading Execution
          </span>
          <strong>Disabled</strong>
        </div>
        <div className="status-row">
          <span>
            <Server size={14} />
            E-Commerce Posting
          </span>
          <strong>Disabled</strong>
        </div>
      </div>
    </section>
  );
}
