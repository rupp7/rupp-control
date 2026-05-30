import { Server, Wifi } from "lucide-react";
import type { ServiceConnectionStatus, ServiceHealth } from "../../services";

function formatStatus(status: ServiceConnectionStatus): string {
  return status.replace("_", " ");
}

interface SystemStatusPanelProps {
  serviceHealth: ServiceHealth[];
  onCheckBackend: () => void;
}

export function SystemStatusPanel({ serviceHealth, onCheckBackend }: SystemStatusPanelProps) {
  return (
    <section className="panel system-panel">
      <div className="section-heading status-heading">
        <div>
          <span className="eyebrow">Stack</span>
          <h2>System Status</h2>
        </div>
        <button className="secondary-button" onClick={onCheckBackend} type="button">
          <Wifi size={15} />
          Test Backend
        </button>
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
