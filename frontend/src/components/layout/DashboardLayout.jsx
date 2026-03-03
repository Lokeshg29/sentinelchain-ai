import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import TopBar from './TopBar';

const DashboardLayout = ({ role, title, trustScore, children }) => {
  return (
    <div className="flex min-h-screen bg-dark">
      <Sidebar role={role} />
      
      <div className="flex-1 ml-64">
        <TopBar title={title} role={role} trustScore={trustScore} />
        
        <main className="p-8">
          {children || <Outlet />}
        </main>
      </div>
    </div>
  );
};

export default DashboardLayout;
