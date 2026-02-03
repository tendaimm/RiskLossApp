import React, { useState, useEffect } from 'react';
import { 
  Shield, TrendingDown, Zap, BarChart3, Clock, AlertTriangle, 
  Play, Binary, Layers, RefreshCw, DollarSign, Activity, FileText, Download 
} from 'lucide-react';
import jsPDF from 'jspdf';
import 'jspdf-autotable';

const RiskDashboard = () => {
  // --- STATE ---
  const [data, setData] = useState({
    portfolio_summary: null,
    segment_analysis: [],
    risk_metrics: null,
    scenario_results: [],
    monteCarlo: null
  });
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [simParams, setSimParams] = useState({ n_simulations: 10000, confidence_level: 0.99 });
  const [scenarioDescriptions, setScenarioDescriptions] = useState({
    "Base": "Normal economic conditions with no stress",
    "Mild_Stress_PD": "20% increase in default probability - mild economic downturn",
    "Mild_Stress_LGD": "10% increase in loss given default - declining collateral values",
    "Severe_Stress": "30% PD increase + 20% LGD increase - severe economic crisis"
  });

  const API_BASE = 'http://localhost:8000/api/v1';

  // Helper functions for scenario styling
  const getScenarioColor = (scenarioName) => {
    switch(scenarioName) {
      case 'Base': return 'border-green-500';
      case 'Mild_Stress_PD': return 'border-yellow-500';
      case 'Mild_Stress_LGD': return 'border-orange-500';
      case 'Severe_Stress': return 'border-red-500';
      default: return 'border-slate-500';
    }
  };

  const getScenarioChangeColor = (changePercent) => {
    if (changePercent === 0) return 'bg-slate-700 text-slate-300';
    if (changePercent > 0 && changePercent <= 15) return 'bg-yellow-900/50 text-yellow-300';
    if (changePercent > 15 && changePercent <= 35) return 'bg-orange-900/50 text-orange-300';
    if (changePercent > 35) return 'bg-red-900/50 text-red-300';
    return 'bg-slate-700 text-slate-300';
  };

  // --- API ACTIONS ---
  const fetchAllData = async () => {
    try {
      const response = await fetch(`${API_BASE}/analytics/dashboard-data`);
      if (!response.ok) throw new Error('Failed to fetch dashboard data');
      const dashboardData = await response.json();
      setData(dashboardData);
    } catch (err) {
      console.error("Connection Error:", err);
    } finally {
      setLoading(false);
    }
  };

  const runSimulation = async () => {
    setRefreshing(true);
    try {
      const res = await fetch(`${API_BASE}/analytics/monte-carlo`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(simParams)
      });
      const mcResult = await res.json();
      setData(prev => ({ ...prev, monteCarlo: mcResult }));
    } catch (err) {
      alert("Simulation failed. Ensure backend is running.");
    } finally {
      setRefreshing(false);
    }
  };

  const exportPDF = () => {
    const doc = new jsPDF();
    doc.setFontSize(18);
    doc.text("Actuarial Risk & Loss Analytics", 14, 20);
    doc.setFontSize(10);
    doc.text(`Generated: ${new Date().toLocaleString()}`, 14, 28);

    doc.autoTable({
      startY: 35,
      head: [['Metric', 'Value']],
      body: [
        ['Total Exposure', `$${data.portfolio_summary?.total_exposure.toLocaleString()}`],
        ['Expected Loss', `$${data.portfolio_summary?.expected_loss.toLocaleString()}`],
        ['99% VaR', data.monteCarlo ? `$${data.monteCarlo.var.toLocaleString()}` : 'N/A'],
        ['Tail VaR (TVaR)', data.monteCarlo ? `$${data.monteCarlo.tvar.toLocaleString()}` : 'N/A'],
      ],
      theme: 'striped'
    });

    doc.autoTable({
      startY: doc.lastAutoTable.finalY + 10,
      head: [['Segment', 'Exposure', 'Default Rate', 'EL']],
      body: data.segment_analysis.map(s => [s.segment, `$${s.exposure_total.toLocaleString()}`, `${(s.default_rate * 100).toFixed(1)}%`, `$${s.expected_loss.toLocaleString()}`]),
    });

    doc.save("risk-report.pdf");
  };

  useEffect(() => { fetchAllData(); }, []);

  if (loading) return <div className="h-screen bg-slate-950 flex items-center justify-center text-indigo-400 font-mono animate-pulse text-xl">INITIALIZING_RISK_ENGINE...</div>;

  return (
    <div className="min-h-screen bg-[#020617] text-slate-300 p-4 md:p-8">
      {/* HEADER */}
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
        <div>
          <h1 className="text-3xl font-black text-white tracking-tighter flex items-center gap-2">
            <Shield className="text-indigo-500" fill="currentColor" size={28} /> Actuarial Risk & Loss Analytics
          </h1>
          <p className="text-slate-500 text-sm font-medium">Portfolio Date: Feb 03, 2026</p>
        </div>
        <div className="flex gap-3">
          <button onClick={exportPDF} className="bg-slate-800 hover:bg-slate-700 text-white px-4 py-2 rounded-lg flex items-center gap-2 text-sm font-bold border border-slate-700 transition-all">
            <Download size={16} /> Export PDF
          </button>
          <button onClick={fetchAllData} className="bg-indigo-600 hover:bg-indigo-500 text-white px-4 py-2 rounded-lg flex items-center gap-2 text-sm font-bold shadow-lg shadow-indigo-500/20 transition-all">
            <RefreshCw size={16} /> Sync API
          </button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* TOP ROW: KPI CARDS */}
        <div className="lg:col-span-12 grid grid-cols-1 md:grid-cols-4 gap-4">
          <StatCard label="Total Exposure" value={data.portfolio_summary ? `$${(data.portfolio_summary.total_exposure/1e6).toFixed(2)}M` : 'Loading...'} icon={<DollarSign/>} color="text-blue-400" />
          <StatCard label="Expected Loss" value={data.portfolio_summary ? `$${data.portfolio_summary.expected_loss.toLocaleString()}` : 'Loading...'} icon={<TrendingDown/>} color="text-red-400" />
          <StatCard label="Avg. LGD" value={data.risk_metrics ? `${(data.risk_metrics.lgd_base*100).toFixed(1)}%` : 'Loading...'} icon={<Zap/>} color="text-indigo-400" />
          <StatCard label="Default Rate" value={data.portfolio_summary ? `${(data.portfolio_summary.overall_default_rate*100).toFixed(1)}%` : 'Loading...'} icon={<Activity/>} color="text-orange-400" />
        </div>

        {/* LEFT: SIMULATION CONTROLS */}
        <div className="lg:col-span-4 space-y-6">
          <div className="bg-slate-900 border border-slate-800 p-6 rounded-2xl shadow-xl">
            <h2 className="text-white font-bold mb-6 flex items-center gap-2">
              <Binary className="text-indigo-400" size={20} /> Monte Carlo Config
            </h2>
            <div className="space-y-4">
              <label className="block">
                <span className="text-xs font-bold text-slate-500 uppercase">Simulations</span>
                <input type="number" value={simParams.n_simulations} onChange={e => setSimParams({...simParams, n_simulations: e.target.value})} 
                       className="w-full bg-black border border-slate-800 rounded-xl p-3 mt-1 text-white focus:ring-2 focus:ring-indigo-500 outline-none" />
              </label>
              <label className="block">
                <span className="text-xs font-bold text-slate-500 uppercase">Confidence Level: {(simParams.confidence_level*100).toFixed(0)}%</span>
                <input type="range" min="0.9" max="0.99" step="0.01" value={simParams.confidence_level} onChange={e => setSimParams({...simParams, confidence_level: e.target.value})}
                       className="w-full accent-indigo-500 mt-2" />
              </label>
              <button onClick={runSimulation} disabled={refreshing} className="w-full bg-indigo-600 hover:bg-indigo-500 text-white font-bold py-4 rounded-xl mt-2 flex items-center justify-center gap-2 transition-all active:scale-95 disabled:opacity-50">
                {refreshing ? <RefreshCw className="animate-spin" /> : <Play fill="currentColor" size={16}/>}
                {refreshing ? "RUNNING..." : "EXECUTE STRESS TEST"}
              </button>
            </div>
          </div>

          {data.monteCarlo && (
            <div className="bg-indigo-950/20 border border-indigo-500/30 p-6 rounded-2xl animate-in fade-in slide-in-from-bottom-4">
              <h3 className="text-indigo-400 font-bold text-xs uppercase mb-4 tracking-widest">Tail Risk Results</h3>
              <div className="space-y-4">
                <div className="flex justify-between border-b border-indigo-500/10 pb-2">
                  <span className="text-slate-400 text-sm italic font-serif">Value at Risk</span>
                  <span className="text-white font-bold">${data.monteCarlo.var.toLocaleString(undefined, {maximumFractionDigits:0})}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400 text-sm italic font-serif text-red-300">Tail VaR</span>
                  <span className="text-red-400 font-bold">${data.monteCarlo.tvar.toLocaleString(undefined, {maximumFractionDigits:0})}</span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* RIGHT: PORTFOLIO BREAKDOWN */}
        <div className="lg:col-span-8">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden">
            <div className="p-6 border-b border-slate-800 flex justify-between items-center bg-slate-900/50">
              <h2 className="text-white font-bold flex items-center gap-2"><Layers size={20} className="text-indigo-400" /> Segment Analysis</h2>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead className="text-[10px] uppercase text-slate-500 font-bold tracking-widest border-b border-slate-800 bg-slate-950/50">
                  <tr>
                    <th className="px-6 py-4">Segment Name</th>
                    <th className="px-6 py-4 text-right">Exposure</th>
                    <th className="px-6 py-4 text-right">Default Rate</th>
                    <th className="px-6 py-4 text-right text-indigo-400">Exp. Loss</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {data.segment_analysis.map((seg, i) => (
                    <tr key={i} className="hover:bg-slate-800/50 transition-colors group">
                      <td className="px-6 py-4 font-bold text-white group-hover:text-indigo-400">{seg.segment}</td>
                      <td className="px-6 py-4 text-right text-slate-400 font-mono">${(seg.exposure_total/1000).toFixed(0)}k</td>
                      <td className="px-6 py-4 text-right text-slate-400">{(seg.default_rate*100).toFixed(1)}%</td>
                      <td className="px-6 py-4 text-right font-black text-white">${seg.expected_loss.toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        {/* BOTTOM ROW: STRESS TESTING SCENARIOS */}
        <div className="lg:col-span-12">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden">
            <div className="p-6 border-b border-slate-800 flex justify-between items-center bg-slate-900/50">
              <h2 className="text-white font-bold flex items-center gap-2">
                <AlertTriangle size={20} className="text-orange-400" /> Stress Testing Results
              </h2>
            </div>
            <div className="p-6">
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {data.scenario_results.map((scenario, i) => (
                  <div key={i} className={`p-4 rounded-xl border-l-4 ${getScenarioColor(scenario.scenario_name)} bg-slate-800/50`}>
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="font-bold text-white text-sm">{scenario.scenario_name.replace('_', ' ')}</h3>
                      <span className={`text-xs font-bold px-2 py-1 rounded ${getScenarioChangeColor(scenario.el_change_percent)}`}>
                        {scenario.el_change_percent > 0 ? '+' : ''}{scenario.el_change_percent.toFixed(1)}%
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 mb-3 leading-relaxed">
                      {scenarioDescriptions[scenario.scenario_name]}
                    </p>
                    <div className="space-y-2">
                      <div className="flex justify-between text-xs">
                        <span className="text-slate-500">PD Stressed:</span>
                        <span className="text-slate-300 font-mono">{(scenario.pd_stressed * 100).toFixed(1)}%</span>
                      </div>
                      <div className="flex justify-between text-xs">
                        <span className="text-slate-500">LGD Stressed:</span>
                        <span className="text-slate-300 font-mono">{(scenario.lgd_stressed * 100).toFixed(1)}%</span>
                      </div>
                      <div className="flex justify-between text-xs border-t border-slate-700 pt-2 mt-2">
                        <span className="text-slate-400 font-semibold">Expected Loss:</span>
                        <span className="text-white font-bold">${scenario.expected_loss.toLocaleString(undefined, {maximumFractionDigits: 0})}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};

// Helper Card Component
const StatCard = ({ label, value, icon, color }) => (
  <div className="bg-slate-900 border border-slate-800 p-6 rounded-2xl shadow-lg">
    <div className={`p-2 rounded-lg bg-slate-950 w-fit mb-4 ${color}`}>{icon}</div>
    <p className="text-slate-500 text-[10px] font-bold uppercase tracking-widest leading-none mb-1">{label}</p>
    <p className="text-2xl font-black text-white tracking-tight">{value}</p>
  </div>
);

export default RiskDashboard;