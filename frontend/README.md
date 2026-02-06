# MGSPE Frontend

React + TypeScript + Vite frontend for the Municipal Growth & Sustainability Projection Engine.

## Tech Stack

- **Framework**: React 18
- **Build Tool**: Vite 7.3.1
- **Language**: TypeScript
- **Routing**: React Router v7
- **HTTP Client**: Axios
- **Charts**: Chart.js + react-chartjs-2
- **UI Components**: Headless UI
- **Icons**: Heroicons
- **Styling**: Tailwind CSS

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- Backend API running on `http://localhost:8000`

### Installation

```bash
npm install
```

### Development

Start the development server:

```bash
npm run dev
```

The application will be available at `http://localhost:5173/`

### Build for Production

```bash
npm run build
```

Preview the production build:

```bash
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/       # Reusable UI components
│   │   ├── ControlPanel.tsx    # Growth assumption sliders
│   │   ├── ProjectionChart.tsx # Financial projection chart
│   │   └── KpiCards.tsx        # Key performance indicators
│   ├── pages/           # Page components
│   │   └── Dashboard.tsx       # Main dashboard
│   ├── services/        # API services
│   │   └── api.ts             # Axios service layer
│   ├── hooks/           # Custom React hooks
│   │   └── useProjection.ts   # Projection state management
│   ├── types/           # TypeScript type definitions
│   │   └── api.ts             # API interface types
│   ├── App.tsx          # Application entry point
│   ├── main.tsx         # React DOM renderer
│   └── index.css        # Global styles + Tailwind
├── .env                 # Environment variables
├── tailwind.config.js   # Tailwind CSS configuration
└── vite.config.ts       # Vite configuration
```

## Environment Variables

Create a `.env` file in the frontend directory:

```
VITE_API_URL=http://localhost:8000/api/v1
```

## Features

### Dashboard

The main dashboard provides:

- **Control Panel**: Adjust growth assumptions
  - Population Growth Rate (0-10%)
  - Revenue Growth Rate (0-10%)
  - Expense Inflation Rate (0-15%)
  - Years to Project (5-50)
  - Quick preset scenarios (Conservative/Moderate/Aggressive)

- **KPI Cards**: Key financial metrics
  - Years to Insolvency
  - Final Fund Balance
  - Annual Surplus/Deficit
  - Revenue Growth
  - Expense Growth
  - Tax Increase Required

- **Projection Chart**: Interactive line chart
  - Total Revenue
  - Total Expenses
  - Fund Balance
  - Capital Triggers (when fired)
  - Solvency Alerts (fiscal cliff warnings)

### API Integration

The frontend connects to the FastAPI backend to:
- Fetch projection data from database
- Run scenario-based projections
- Display solvency alerts and tax calculations
- Show capital trigger events

## Sample Usage

1. Start the backend API server (see backend README)
2. Start the frontend dev server: `npm run dev`
3. Open `http://localhost:5173/` in your browser
4. Adjust growth assumptions using the sliders
5. Click "Run Projection" to see results
6. View KPIs, charts, and solvency alerts

## Development Notes

- The app uses the hardcoded district ID `74c64a1a-470c-480d-9db6-89c07c10eccc` (Sample County)
- Authentication with Azure AD is prepared but not yet implemented
- API error handling is built into the axios interceptors
- All components are typed with TypeScript for type safety

## Future Enhancements

- [ ] Azure AD authentication
- [ ] Multi-district selection
- [ ] Scenario management (save/load)
- [ ] Export charts as PDF
- [ ] Advanced filtering and comparisons
- [ ] Real-time collaboration features
