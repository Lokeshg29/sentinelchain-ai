import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Shield, User, ArrowRight } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const LoginPage = () => {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [selectedRole, setSelectedRole] = useState('');

  const roles = [
    { value: 'supplier', label: 'Supplier', color: 'blue' },
    { value: 'carrier', label: 'Carrier', color: 'purple' },
    { value: 'distributor', label: 'Distributor', color: 'green' },
    { value: 'admin', label: 'Admin', color: 'amber' },
  ];

  const handleLogin = () => {
    if (selectedRole) {
      login(selectedRole);
      navigate(`/dashboard/${selectedRole}`);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark via-dark-light to-dark flex items-center justify-center p-6">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            <Shield className="text-primary" size={40} />
            <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
              SentinelChain AI
            </h1>
          </div>
          <p className="text-slate-400">Select your role to continue</p>
        </div>

        <div className="card">
          <div className="mb-6">
            <label className="block text-sm font-medium text-slate-300 mb-3">
              Select Role
            </label>
            
            <div className="space-y-3">
              {roles.map((role) => (
                <button
                  key={role.value}
                  onClick={() => setSelectedRole(role.value)}
                  className={`w-full p-4 rounded-lg border-2 transition-all duration-200 flex items-center gap-3 ${
                    selectedRole === role.value
                      ? 'border-primary bg-primary/10 shadow-lg'
                      : 'border-slate-600 hover:border-slate-500 bg-dark'
                  }`}
                >
                  <div className={`p-2 rounded-lg ${
                    selectedRole === role.value ? 'bg-primary/20' : 'bg-dark-lighter'
                  }`}>
                    <User size={20} className={selectedRole === role.value ? 'text-primary' : 'text-slate-400'} />
                  </div>
                  <span className={`text-lg font-semibold ${
                    selectedRole === role.value ? 'text-white' : 'text-slate-300'
                  }`}>
                    {role.label}
                  </span>
                </button>
              ))}
            </div>
          </div>

          <button
            onClick={handleLogin}
            disabled={!selectedRole}
            className={`w-full py-3 rounded-lg font-semibold transition-all duration-200 flex items-center justify-center gap-2 ${
              selectedRole
                ? 'bg-primary hover:bg-primary-hover text-white shadow-lg hover:shadow-xl'
                : 'bg-dark-lighter text-slate-500 cursor-not-allowed'
            }`}
          >
            Continue to Dashboard
            <ArrowRight size={20} />
          </button>
        </div>

        <p className="text-center text-slate-500 text-sm mt-6">
          Demo mode - No authentication required
        </p>
      </div>
    </div>
  );
};

export default LoginPage;
