/**
 * Visual timeline showing shipment status progression
 */
const StatusTimeline = ({ shipment }) => {
  const statuses = [
    { key: 'CREATED', label: 'Created', icon: '📝' },
    { key: 'ACCEPTED', label: 'Accepted', icon: '✅' },
    { key: 'IN_TRANSIT', label: 'In Transit', icon: '🚚' },
    { key: 'DELIVERED', label: 'Delivered', icon: '📦' }
  ];
  
  // Handle special statuses
  const currentStatus = shipment.shipment_status;
  let currentIndex = statuses.findIndex(s => s.key === currentStatus);
  
  // If DELAYED, show as IN_TRANSIT with warning
  if (currentStatus === 'DELAYED') {
    currentIndex = 2; // IN_TRANSIT position
  }
  
  // If REJECTED or CANCELLED, show as stopped at CREATED
  if (currentStatus === 'REJECTED' || currentStatus === 'CANCELLED') {
    currentIndex = 0;
  }
  
  return (
    <div className="py-6">
      <div className="flex items-center justify-between relative">
        {statuses.map((status, index) => (
          <div key={status.key} className="flex items-center flex-1">
            {/* Status Node */}
            <div className="flex flex-col items-center relative z-10">
              <div className={`
                w-12 h-12 rounded-full flex items-center justify-center border-2 transition-all
                ${index <= currentIndex 
                  ? 'bg-green-500 border-green-500 shadow-lg' 
                  : 'bg-slate-700 border-slate-600'
                }
                ${currentStatus === 'DELAYED' && index === 2 
                  ? 'bg-amber-500 border-amber-500 animate-pulse' 
                  : ''
                }
                ${(currentStatus === 'REJECTED' || currentStatus === 'CANCELLED') && index === 0
                  ? 'bg-red-500 border-red-500'
                  : ''
                }
              `}>
                <span className="text-2xl">{status.icon}</span>
              </div>
              <span className={`
                mt-2 text-sm font-medium
                ${index <= currentIndex ? 'text-white' : 'text-slate-500'}
              `}>
                {status.label}
              </span>
              {currentStatus === 'DELAYED' && index === 2 && (
                <span className="mt-1 text-xs text-amber-400 font-semibold">
                  ⚠️ Delayed
                </span>
              )}
            </div>
            
            {/* Connecting Line */}
            {index < statuses.length - 1 && (
              <div className={`
                flex-1 h-1 mx-2 transition-all
                ${index < currentIndex 
                  ? 'bg-green-500' 
                  : 'bg-slate-700'
                }
              `} />
            )}
          </div>
        ))}
      </div>
      
      {/* Status Messages */}
      {currentStatus === 'REJECTED' && (
        <div className="mt-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg">
          <p className="text-sm text-red-400">
            ❌ Shipment was rejected by distributor
          </p>
        </div>
      )}
      {currentStatus === 'CANCELLED' && (
        <div className="mt-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg">
          <p className="text-sm text-red-400">
            ❌ Shipment was cancelled
          </p>
        </div>
      )}
      {currentStatus === 'DELAYED' && (
        <div className="mt-4 p-3 bg-amber-500/10 border border-amber-500/30 rounded-lg">
          <p className="text-sm text-amber-400">
            ⚠️ Shipment is experiencing delays
          </p>
        </div>
      )}
    </div>
  );
};

export default StatusTimeline;
