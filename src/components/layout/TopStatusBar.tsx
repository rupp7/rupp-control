import { Clock, RadioTower, ShieldAlert, Zap } from "lucide-react";
import { formatTime } from "../../utils/time";

interface TopStatusBarProps {
  activeCount: number;
  approvalCount: number;
  runningCount: number;
  currentTime: Date;
}

export function TopStatusBar({
  activeCount,
  approvalCount,
  runningCount,
  currentTime,
}: TopStatusBarProps) {
  return (
    <header className="top-status-bar">
      <div className="brand-lockup">
        <RadioTower size={22} />
        <div>
          <span className="eyebrow">Local Desktop</span>
          <h1>Mission Control</h1>
        </div>
      </div>
      <div className="status-metrics">
        <span>
          <Clock size={16} />
          {formatTime(currentTime)}
        </span>
        <span>
          <Zap size={16} />
          {activeCount} active
        </span>
        <span>
          <ShieldAlert size={16} />
          {approvalCount} approvals
        </span>
        <span>{runningCount} running</span>
      </div>
    </header>
  );
}
