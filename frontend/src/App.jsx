import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import SupplierDashboard from './pages/dashboards/SupplierDashboard';
import CarrierDashboard from './pages/dashboards/CarrierDashboard';
import DistributorDashboard from './pages/dashboards/DistributorDashboard';
import AdminDashboard from './pages/dashboards/AdminDashboard';
import ShipmentDetailPage from './pages/ShipmentDetailPage';
import BlockchainPage from './pages/BlockchainPage';
import ShipmentsPage from './pages/ShipmentsPage';
import TrustOverviewPage from './pages/TrustOverviewPage';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        
        <Route path="/dashboard/supplier" element={<SupplierDashboard />} />
        <Route path="/dashboard/carrier" element={<CarrierDashboard />} />
        <Route path="/dashboard/distributor" element={<DistributorDashboard />} />
        <Route path="/dashboard/admin" element={<AdminDashboard />} />
        
        <Route path="/dashboard/:role/shipments" element={<ShipmentsPage />} />
        <Route path="/dashboard/:role/trust" element={<TrustOverviewPage />} />
        
        <Route path="/shipment/:id" element={<ShipmentDetailPage />} />
        <Route path="/blockchain" element={<BlockchainPage />} />
        
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  );
}

export default App;
