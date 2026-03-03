# SentinelChain AI - Frontend

Enterprise-grade React frontend for AI-powered supply chain risk intelligence platform.

## Tech Stack

- **React** (Vite)
- **TailwindCSS** - Utility-first CSS
- **React Router** - Client-side routing
- **Axios** - API communication
- **Recharts** - Data visualization
- **Lucide React** - Modern icons

## Design System

### Theme
- **Background**: Dark (`#0f172a`)
- **Cards**: Dark Light (`#1e293b`)
- **Primary**: Blue (`#3b82f6`)
- **Accent Colors**: Green (success), Amber (warning), Red (danger)

### Typography
- **Font**: Inter (Google Fonts)
- **Hierarchy**: Clear visual structure with appropriate font weights

### Components
- Modern card-based layouts
- Smooth transitions and hover effects
- Professional badges and status indicators
- Gradient accents for visual interest

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── common/            # Reusable UI components
│   │   │   ├── KPICard.jsx
│   │   │   ├── RiskBadge.jsx
│   │   │   ├── BlockchainBadge.jsx
│   │   │   ├── TrustScoreBar.jsx
│   │   │   └── ProgressBar.jsx
│   │   └── layout/            # Layout components
│   │       ├── Sidebar.jsx
│   │       ├── TopBar.jsx
│   │       └── DashboardLayout.jsx
│   ├── pages/
│   │   ├── LandingPage.jsx
│   │   ├── LoginPage.jsx
│   │   ├── ShipmentDetailPage.jsx
│   │   ├── BlockchainPage.jsx
│   │   └── dashboards/
│   │       ├── SupplierDashboard.jsx
│   │       ├── CarrierDashboard.jsx
│   │       ├── DistributorDashboard.jsx
│   │       └── AdminDashboard.jsx
│   ├── services/
│   │   └── api.js             # Axios API service
│   ├── utils/
│   │   └── helpers.js         # Utility functions
│   ├── App.jsx               # Main app with routing
│   ├── main.jsx              # React entry point
│   └── index.css             # Tailwind + custom styles
├── public/
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
└── postcss.config.js
```

## Features

### Landing Page (`/`)
- Hero section with value proposition
- Feature highlights (AI, Agentic Intelligence, Blockchain)
- Call-to-action buttons
- Modern gradient design

### Login Page (`/login`)
- Role selection (Supplier, Carrier, Distributor, Admin)
- Clean, professional UI
- No authentication logic (demo mode)

### Role-Based Dashboards

#### Supplier Dashboard (`/dashboard/supplier`)
- KPIs: Active shipments, High risk alerts, Avg carrier trust, Blockchain logs
- Carrier intelligence table with trust scores
- Create shipment booking form
- Active shipments overview

#### Carrier Dashboard (`/dashboard/carrier`)
- KPIs: Assigned shipments, High risk flags, Trust score, Performance %
- My shipments table
- Performance tracking

#### Distributor Dashboard (`/dashboard/distributor`)
- KPIs: Incoming shipments, High risk incoming, Avg supplier trust, On-time rate
- Incoming orders table
- Risk status display

#### Admin Dashboard (`/dashboard/admin`)
- Network-wide KPIs
- Actor trust rankings
- System health status (ML model, AI agents, Blockchain service)
- High risk shipments table

### Shipment Detail Page (`/shipment/:id`)
- Complete shipment information
- Risk level and blockchain verification
- Progress tracking with animated bar
- Trust scores for all actors
- **AI Agent Recommendations Panel** (key feature)
  - Delay Agent insights
  - Escalation Agent warnings
  - Recovery Agent action items
- Risk timeline
- Blockchain transaction details

### Blockchain Log View (`/blockchain`)
- All blockchain-logged events
- Critical HIGH-risk events only
- Transaction IDs and timestamps
- Algorand network badge
- Explorer integration (placeholder)

## API Integration

Backend API base URL: `http://localhost:8000`

### Endpoints Used
- `GET /shipments` - Get all shipments
- `GET /shipment/:id` - Get shipment details
- `GET /shipment/:id/recommendations` - Get AI agent recommendations
- `GET /actors/trust` - Get all actor trust scores
- `POST /shipments/create` - Create new shipment

## Getting Started

### Prerequisites
- Node.js 18+ 
- npm or yarn
- Backend running on `http://localhost:8000`

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Development
Server will run at `http://localhost:5173` by default.

### Environment Setup
Create `.env` file if you need to customize API URL:

```
VITE_API_BASE_URL=http://localhost:8000
```

## Key UI Components

### KPICard
- Displays metrics with icons
- Optional trend indicators
- Color-coded by type

### RiskBadge
- LOW (green), MEDIUM (amber), HIGH (red)
- Consistent styling across app

### BlockchainBadge
- Shows verification status
- Chain icon + "Verified" text
- Only appears when blockchain_logged = true

### TrustScoreBar
- Horizontal progress bar
- Color-coded by score range
- Shows status (Reliable, Good, Monitor, High Risk)

### ProgressBar
- Animated shipment progress
- Percentage display
- Gradient fill effect

## Design Principles

1. **Professional First** - Enterprise SaaS aesthetic
2. **Dark Theme** - Reduces eye strain, modern look
3. **Clear Hierarchy** - Important info stands out
4. **Consistent Spacing** - 8px grid system
5. **Smooth Transitions** - 200ms duration for interactions
6. **Accessible Colors** - WCAG AA compliant contrast ratios

## Responsive Design

- **Desktop**: Full layout with sidebar
- **Tablet**: Optimized grid layouts
- **Mobile**: Stacked components, collapsible sidebar

## Performance Optimizations

- Code splitting by route
- Lazy loading for heavy components
- Optimized re-renders with React.memo where needed
- Vite's fast HMR for development

## Future Enhancements

- [ ] Real-time WebSocket updates
- [ ] Toast notifications for risk alerts
- [ ] Advanced filtering and search
- [ ] Data export functionality
- [ ] Dark/Light theme toggle
- [ ] Multi-language support
- [ ] PDF report generation
- [ ] Advanced charts with Recharts

## Troubleshooting

### Port Already in Use
```bash
# Check what's running on port 5173
netstat -ano | findstr :5173

# Kill the process or use different port
npm run dev -- --port 3000
```

### API Connection Issues
- Ensure backend is running on port 8000
- Check CORS settings in backend
- Verify API_BASE_URL in api.js

### Styling Not Loading
```bash
# Rebuild Tailwind
npm run build

# Clear cache and restart
rm -rf node_modules .vite
npm install
npm run dev
```

## Contributing

When adding new features:
1. Follow existing component patterns
2. Use Tailwind utility classes
3. Keep components small and focused
4. Add proper PropTypes or TypeScript types
5. Test across different screen sizes

## License

Proprietary - SentinelChain AI © 2026

---

**Built for hackathon demonstration. Production-ready architecture.**
