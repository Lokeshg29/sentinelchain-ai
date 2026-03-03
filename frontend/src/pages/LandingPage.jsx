import { useNavigate } from 'react-router-dom';
import { Shield, Brain, Blocks, ArrowRight, CheckCircle } from 'lucide-react';

const LandingPage = () => {
  const navigate = useNavigate();

  const features = [
    {
      icon: Brain,
      title: 'AI Risk Monitoring',
      description: 'Advanced ML algorithms detect anomalies and predict risks in real-time across your supply chain.',
    },
    {
      icon: Shield,
      title: 'Agentic Intelligence',
      description: 'Multiple specialized AI agents collaborate to provide actionable insights and recommendations.',
    },
    {
      icon: Blocks,
      title: 'Blockchain Audit Trail',
      description: 'Critical events immutably logged on Algorand blockchain for complete transparency and trust.',
    },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark via-dark-light to-dark">
      <nav className="p-6 flex items-center justify-between max-w-7xl mx-auto">
        <div className="flex items-center gap-3">
          <Shield className="text-primary" size={32} />
          <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
            SentinelChain AI
          </h1>
        </div>
        <div className="flex gap-4">
          <button onClick={() => navigate('/login')} className="btn-secondary">
            Login
          </button>
        </div>
      </nav>

      <section className="max-w-7xl mx-auto px-6 py-20">
        <div className="text-center mb-16">
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary/10 border border-primary/30 rounded-full text-primary text-sm font-semibold mb-6">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-primary opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-primary"></span>
            </span>
            Powered by Agentic AI & Blockchain
          </div>
          
          <h2 className="text-6xl font-bold mb-6 bg-gradient-to-r from-white via-blue-100 to-cyan-200 bg-clip-text text-transparent">
            Agentic Supply Chain Risk Intelligence
          </h2>
          
          <p className="text-xl text-slate-300 max-w-3xl mx-auto mb-8">
            Proactive risk monitoring, AI-powered insights, and immutable blockchain verification
            for enterprise supply chain operations.
          </p>
          
          <div className="flex gap-4 justify-center">
            <button onClick={() => navigate('/login')} className="btn-primary flex items-center gap-2">
              Get Started
              <ArrowRight size={20} />
            </button>
            <button className="btn-secondary">
              View Demo
            </button>
          </div>
        </div>

        <div className="grid md:grid-cols-3 gap-8 mb-16">
          {features.map((feature, index) => (
            <div key={index} className="card group hover:border-primary/50 transition-all duration-300">
              <div className="mb-4 p-3 bg-primary/10 rounded-lg w-fit group-hover:scale-110 transition-transform duration-300">
                <feature.icon size={32} className="text-primary" />
              </div>
              <h3 className="text-xl font-bold mb-3 text-white">{feature.title}</h3>
              <p className="text-slate-400">{feature.description}</p>
            </div>
          ))}
        </div>

        <div className="card bg-gradient-to-r from-primary/10 to-cyan-500/10 border-primary/30">
          <div className="flex flex-col md:flex-row items-center justify-between gap-8">
            <div className="flex-1">
              <h3 className="text-2xl font-bold mb-4 text-white">Why SentinelChain AI?</h3>
              <ul className="space-y-3">
                {[
                  'Real-time anomaly detection with IsolationForest ML',
                  'Three specialized AI agents: Delay, Escalation, Recovery',
                  'Dynamic trust scoring for all supply chain actors',
                  'Blockchain verification for critical HIGH-risk events',
                  'Role-based dashboards for Suppliers, Carriers, Distributors',
                ].map((item, i) => (
                  <li key={i} className="flex items-start gap-3 text-slate-300">
                    <CheckCircle size={20} className="text-green-400 mt-0.5 flex-shrink-0" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>
            
            <div className="card bg-dark border-primary/50 p-8">
              <div className="text-center">
                <div className="text-5xl font-bold bg-gradient-to-r from-green-400 to-emerald-400 bg-clip-text text-transparent mb-2">
                  99.9%
                </div>
                <p className="text-slate-400">Risk Detection Rate</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <footer className="border-t border-slate-700 py-8 text-center text-slate-500">
        <p>© 2026 SentinelChain AI. Enterprise Supply Chain Risk Intelligence.</p>
      </footer>
    </div>
  );
};

export default LandingPage;
