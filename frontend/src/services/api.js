import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const shipmentAPI = {
  // Get all shipments
  getShipments: async () => {
    const response = await apiClient.get('/shipments');
    return response.data;
  },

  // Get shipment details
  getShipmentDetails: async (shipmentId) => {
    const response = await apiClient.get(`/shipment/${shipmentId}`);
    return response.data;
  },

  // Get agent recommendations (AI AGENTS - KEY FEATURE)
  getRecommendations: async (shipmentId) => {
    const response = await apiClient.get(`/shipment/${shipmentId}/recommendations`);
    return response.data;
  },

  // Create new shipment
  createShipment: async (data) => {
    const response = await apiClient.post('/shipments/create', data);
    return response.data;
  },

  // Analyze booking (before shipment starts)
  analyzeBooking: async (carrierId, plannedDuration) => {
    const response = await apiClient.post('/shipments/booking-analysis', null, {
      params: { carrier_id: carrierId, planned_duration: plannedDuration }
    });
    return response.data;
  },

  // Get actors trust scores (FIXED: was /actors/trust, now /actors)
  getActorsTrust: async () => {
    const response = await apiClient.get('/actors');
    return response.data;
  },

  // Get blockchain logs
  getBlockchainLogs: async () => {
    const response = await apiClient.get('/blockchain');
    return response.data;
  },

  // ============================================================================
  // ROLE-SPECIFIC ENDPOINTS
  // ============================================================================

  // Get shipments for specific supplier
  getSupplierShipments: async (supplierId) => {
    const response = await apiClient.get(`/supplier/${supplierId}/shipments`);
    return response.data;
  },

  // Get shipments for specific carrier
  getCarrierShipments: async (carrierId) => {
    const response = await apiClient.get(`/carrier/${carrierId}/shipments`);
    return response.data;
  },

  // Get shipments for specific distributor
  getDistributorShipments: async (distributorId) => {
    const response = await apiClient.get(`/distributor/${distributorId}/shipments`);
    return response.data;
  },

  // Get actor's own trust score
  getMyTrust: async (actorId) => {
    const response = await apiClient.get(`/actor/${actorId}/trust`);
    return response.data;
  },

  // Get system statistics (admin only)
  getSystemStats: async () => {
    const response = await apiClient.get('/stats/system');
    return response.data;
  },

  // Get trust overview for supplier
  getSupplierTrustOverview: async (supplierId) => {
    const response = await apiClient.get(`/supplier/${supplierId}/trust-overview`);
    return response.data;
  },

  // Get trust overview for carrier
  getCarrierTrustOverview: async (carrierId) => {
    const response = await apiClient.get(`/carrier/${carrierId}/trust-overview`);
    return response.data;
  },

  // Get trust overview for distributor
  getDistributorTrustOverview: async (distributorId) => {
    const response = await apiClient.get(`/distributor/${distributorId}/trust-overview`);
    return response.data;
  },

  // Verify blockchain transaction
  verifyBlockchain: async (shipmentId) => {
    const response = await apiClient.get(`/blockchain/verify/${shipmentId}`);
    return response.data;
  },

  // Get blockchain stats
  getBlockchainStats: async () => {
    const response = await apiClient.get(`/blockchain/stats`);
    return response.data;
  },

  // ============================================================================
  // LIFECYCLE MANAGEMENT ENDPOINTS (NEW)
  // ============================================================================

  // Accept shipment (Distributor only)
  acceptShipment: async (shipmentId, userRole = 'distributor') => {
    const response = await apiClient.post(`/shipments/${shipmentId}/accept`, null, {
      headers: { 'X-User-Role': userRole }
    });
    return response.data;
  },

  // Reject shipment (Distributor only)
  rejectShipment: async (shipmentId, reason, userRole = 'distributor') => {
    const response = await apiClient.post(`/shipments/${shipmentId}/reject`, 
      { reason },
      { headers: { 'X-User-Role': userRole } }
    );
    return response.data;
  },

  // Update shipment status (Carrier only)
  updateShipmentStatus: async (shipmentId, newStatus, userRole = 'carrier') => {
    const response = await apiClient.put(`/shipments/${shipmentId}/status`,
      { new_status: newStatus },
      { headers: { 'X-User-Role': userRole } }
    );
    return response.data;
  },

  // Report incident (Carrier/Supplier)
  reportIncident: async (shipmentId, incident, userRole = 'carrier') => {
    const response = await apiClient.post(`/shipments/${shipmentId}/report-incident`,
      incident,
      { headers: { 'X-User-Role': userRole } }
    );
    return response.data;
  },

  // Get trust history for actor
  getTrustHistory: async (actorId) => {
    const response = await apiClient.get(`/actors/${actorId}/trust-history`);
    return response.data;
  },
};

// Simplified exports for common use
export const api = {
  // Shipments
  getShipments: shipmentAPI.getShipments,
  getShipmentDetails: shipmentAPI.getShipmentDetails,
  getRecommendations: shipmentAPI.getRecommendations,
  createShipment: shipmentAPI.createShipment,
  analyzeBooking: shipmentAPI.analyzeBooking,
  
  // Actors
  getActors: shipmentAPI.getActorsTrust,
  getMyTrust: shipmentAPI.getMyTrust,
  
  // Role-specific
  getSupplierShipments: shipmentAPI.getSupplierShipments,
  getCarrierShipments: shipmentAPI.getCarrierShipments,
  getDistributorShipments: shipmentAPI.getDistributorShipments,
  
  // Trust overviews
  getSupplierTrustOverview: shipmentAPI.getSupplierTrustOverview,
  getCarrierTrustOverview: shipmentAPI.getCarrierTrustOverview,
  getDistributorTrustOverview: shipmentAPI.getDistributorTrustOverview,
  
  // Blockchain
  getBlockchainLogs: shipmentAPI.getBlockchainLogs,
  verifyBlockchain: shipmentAPI.verifyBlockchain,
  getBlockchainStats: shipmentAPI.getBlockchainStats,
  
  // Admin
  getSystemStats: shipmentAPI.getSystemStats,

  // Lifecycle management (NEW)
  acceptShipment: shipmentAPI.acceptShipment,
  rejectShipment: shipmentAPI.rejectShipment,
  updateShipmentStatus: shipmentAPI.updateShipmentStatus,
  reportIncident: shipmentAPI.reportIncident,
  getTrustHistory: shipmentAPI.getTrustHistory,
};

export default api;
