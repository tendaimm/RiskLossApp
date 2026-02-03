# Enterprise Risk Management System

A comprehensive credit risk loss modeling and scenario analysis platform built from Jupyter notebook analytics into a production-ready enterprise application.

## Features

- **Real-time Dashboard** - Portfolio KPIs, segment analysis, and risk indicators
- **Interactive Scenario Testing** - Predefined and custom stress test scenarios
- **Monte Carlo Simulation** - VaR/TVaR calculations and loss distribution analysis  
- **Portfolio Analytics** - Detailed segment breakdowns and risk profiling
- **Modern UI** - React-based responsive interface with real-time data refresh

## Architecture

### Backend (FastAPI)
- **Portfolio API** - Summary metrics, segment analysis, risk parameters
- **Scenarios API** - Stress testing with custom multipliers
- **Analytics API** - Monte Carlo simulations and loss distributions
- **Data Processing** - Based on validated notebook logic

### Frontend (React + TypeScript)
- **Dashboard** - Real-time KPI monitoring with charts
- **Portfolio** - Detailed segment analysis and risk metrics
- **Scenarios** - Interactive stress testing interface
- **Analytics** - Advanced Monte Carlo analysis and visualizations

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Portfolio data file: `notebooks/data/clean_portfolio.csv`

### Backend Setup
```bash
cd app/backend
pip install -r requirements.txt
python -m app.main
```
API will be available at `http://localhost:8000`

### Frontend Setup
```bash
cd app/frontend
npm install
npm run dev
```
Application will be available at `http://localhost:3000`

## Data Requirements

The system expects a CSV file at `notebooks/data/clean_portfolio.csv` with columns:
- `policy_id` - Unique policy identifier
- `segment` - Risk segment (Prime, Near-Prime, Subprime)
- `exposure` - Policy exposure amount
- `default_flag` - Binary default indicator (0/1)
- `recovery_rate` - Recovery rate for defaulted policies
- `interest_rate` - Policy interest rate
- `origination_date` - Policy origination date
- `region` - Geographic region
- `months_on_book` - Policy tenure in months
- `lgd` - Loss given default (calculated)
- `loss_amount` - Expected loss amount (calculated)
- `year` - Origination year

## API Endpoints

### Portfolio Endpoints
- `GET /api/v1/portfolio/summary` - Portfolio summary metrics
- `GET /api/v1/portfolio/segments` - Segment analysis
- `GET /api/v1/portfolio/risk-metrics` - Base risk parameters
- `POST /api/v1/portfolio/refresh` - Force data refresh

### Scenario Endpoints  
- `GET /api/v1/scenarios/default` - Run predefined scenarios
- `POST /api/v1/scenarios/custom` - Run custom scenarios
- `POST /api/v1/scenarios/single` - Run single scenario
- `GET /api/v1/scenarios/templates` - Get scenario templates

### Analytics Endpoints
- `POST /api/v1/analytics/monte-carlo` - Monte Carlo simulation
- `GET /api/v1/analytics/loss-distribution` - Loss distribution data
- `GET /api/v1/analytics/quick-metrics` - Quick dashboard metrics
- `GET /api/v1/analytics/dashboard-data` - Comprehensive dashboard data

## Configuration

### Backend Configuration
Environment variables (create `.env` in backend folder):
```
HOST=127.0.0.1
PORT=8000
DEBUG=True
DATA_PATH=../../../notebooks/data
PORTFOLIO_FILE=clean_portfolio.csv
DEFAULT_SIMULATIONS=10000
VAR_CONFIDENCE=0.99
```

### Frontend Configuration
The frontend automatically proxies API requests to `http://localhost:8000` during development.

## Deployment

### Backend Production
```bash
cd app/backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend Production
```bash
cd app/frontend
npm run build
# Serve dist folder with your preferred web server
```

## Risk Model Logic

The system implements the standard credit risk formula:
**Expected Loss = PD × LGD × EAD**

### Stress Testing
Scenarios apply multipliers to base parameters:
- **PD Multiplier** - Adjusts probability of default
- **LGD Multiplier** - Adjusts loss given default severity

### Monte Carlo Simulation
- Simulates portfolio losses using binomial distribution
- Calculates VaR (Value at Risk) and TVaR (Tail VaR)
- Generates loss distribution histograms for visualization

## Development

### Backend Development
```bash
cd app/backend  
pip install -r requirements.txt
python -m app.main  # Development server with auto-reload
```

### Frontend Development
```bash
cd app/frontend
npm install
npm run dev  # Vite dev server with hot reload
```

### Code Structure

**Backend:**
- `app/main.py` - FastAPI application and routes
- `app/models/` - Pydantic data models
- `app/services/` - Business logic and data processing  
- `app/routers/` - API route handlers
- `app/core/` - Configuration and utilities

**Frontend:**
- `src/pages/` - Main application pages
- `src/components/` - Reusable UI components
- `src/services/` - API client functions
- `src/types/` - TypeScript type definitions
- `src/utils/` - Utility functions

## License

Private enterprise application - All rights reserved.
