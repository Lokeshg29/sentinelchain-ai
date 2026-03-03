import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Home, Package, Users, Shield, LogOut } from 'lucide-react';

const Sidebar = ({ role }) => {
  const location = useLocation();
  const navigate = useNavigate();

  const menuItems = [
    { icon: Home, label: 'Dashboard', path: `/dashboard/${role}` },
    { icon: Package, label: 'Shipments', path: `/dashboard/${role}/shipments` },
    { icon: Users, label: 'Trust Overview', path: `/dashboard/${role}/trust` },
    { icon: Shield, label: 'Blockchain Logs', path: '/blockchain' },
  ];

  const handleLogout = () => {
    navigate('/');
  };

  return (
    <div className="w-64 bg-dark-light border-r border-slate-700 h-screen fixed left-0 top-0 flex flex-col">
      <div className="p-6 border-b border-slate-700">
        <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
          SentinelChain AI
        </h1>
        <p className="text-sm text-slate-400 mt-1">Risk Intelligence</p>
      </div>

      <nav className="flex-1 p-4">
        <ul className="space-y-2">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path || 
                            (item.path.includes('/shipments') && location.pathname.includes('/shipment/'));
            
            return (
              <li key={item.path}>
                <Link
                  to={item.path}
                  className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-200 ${
                    isActive
                      ? 'bg-primary text-white shadow-lg'
                      : 'text-slate-300 hover:bg-dark-lighter hover:text-white'
                  }`}
                >
                  <Icon size={20} />
                  <span className="font-medium">{item.label}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>

      <div className="p-4 border-t border-slate-700">
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 px-4 py-3 rounded-lg w-full text-slate-300 hover:bg-red-500/10 hover:text-red-400 transition-all duration-200"
        >
          <LogOut size={20} />
          <span className="font-medium">Logout</span>
        </button>
      </div>
    </div>
  );
};

export default Sidebar;
