import React, { useEffect, useState } from 'react';
import { Shield, ShieldAlert, ShieldCheck } from 'lucide-react';

const RiskPanel = () => {
  const [risks, setRisks] = useState({});
  const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

  useEffect(() => {
    const fetchRisks = async () => {
      try {
        const res = await fetch(`${API_URL}/dashboard/risks`);
        if (res.ok) {
          const data = await res.json();
          setRisks(data.risk_scores || {});
        }
      } catch (error) {
        console.error("Error fetching risk scores:", error);
      }
    };

    fetchRisks();
    const interval = setInterval(fetchRisks, 5000);
    return () => clearInterval(interval);
  }, []);

  // Sort risks by highest score first
  const sortedEndpoints = Object.entries(risks).sort((a, b) => b[1] - a[1]);

  if (sortedEndpoints.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-48 text-slate-500">
        <ShieldCheck className="h-10 w-10 mb-2 text-green-500" />
        <p>All APIs Secure. No risks detected.</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {sortedEndpoints.map(([endpoint, scoreStr]) => {
        const score = parseFloat(scoreStr);
        let colorClass = 'text-green-500 bg-green-50 dark:bg-green-900/20';
        let barColor = 'bg-green-500';
        let Icon = ShieldCheck;

        if (score > 75) {
          colorClass = 'text-red-500 bg-red-50 dark:bg-red-900/20';
          barColor = 'bg-red-500';
          Icon = ShieldAlert;
        } else if (score > 40) {
          colorClass = 'text-amber-500 bg-amber-50 dark:bg-amber-900/20';
          barColor = 'bg-amber-500';
          Icon = Shield;
        }

        return (
          <div key={endpoint} className={`p-3 rounded-lg border border-slate-100 dark:border-slate-700 ${colorClass}`}>
            <div className="flex justify-between items-center mb-2">
              <div className="flex items-center space-x-2">
                <Icon className="h-4 w-4" />
                <span className="font-medium text-sm text-slate-700 dark:text-slate-200 truncate max-w-[150px]" title={endpoint}>
                  {endpoint}
                </span>
              </div>
              <span className="font-bold">{score.toFixed(1)}%</span>
            </div>

            <div className="w-full bg-slate-200 dark:bg-slate-700 rounded-full h-1.5">
              <div
                className={`${barColor} h-1.5 rounded-full`}
                style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
              ></div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default RiskPanel;
