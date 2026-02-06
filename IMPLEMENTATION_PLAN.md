# MGSPE Implementation Plan
**Municipal Growth & Sustainability Projection Engine**  
*Tracking Document - Updated: February 5, 2026*

---

## 🎯 Project Goals
- [ ] Deliver fiscal cliff visualization tool for county government
- [ ] Enable scenario modeling with adjustable growth assumptions
- [ ] Calculate precise tax adjustments needed to maintain solvency
- [ ] Ensure secure, auditable access control via Azure AD

---

## 📋 Phase 1: Core Engine Prototype (Weeks 1-2)
**Goal:** Validate mathematical models with working proof-of-concept

### Backend Setup
- [x] Initialize Python project structure
  - [x] Create virtual environment (`python -m venv venv`)
  - [x] Install FastAPI, Uvicorn, Pydantic, NumPy, Pandas
  - [x] Create `requirements.txt` with pinned versions
  - [x] Set up `.gitignore` (exclude venv, `.env`, `__pycache__`)
- [x] Configure project structure
  ```
  backend/
    ├── app/
    │   ├── __init__.py
    │   ├── main.py
    │   ├── models/
    │   ├── routers/
    │   └── services/
    ├── tests/
    └── requirements.txt
  ```

### Security - Phase 1
- [x] Create `.env.example` template (never commit `.env`)
- [x] Add environment variable validation using Pydantic Settings
- [x] Implement CORS with explicit allowed origins (no wildcard `*`)
- [x] Add input validation for all API endpoints using Pydantic models
- [x] Set up logging framework (exclude sensitive data from logs)

### Mathematical Engine
- [x] Implement Layer A: Linear Projection
  - [x] Create `ProjectionEngine` class
  - [x] Implement revenue projection: `Current_Rev × (1 + growth_rate)^t`
  - [x] Implement expense projection: `Current_Exp × (1 + inflation_rate)^t`
  - [x] Add unit tests for compound growth calculations
- [x] Create `/api/v1/project` endpoint
  - [x] Accept: district_id, start_year, years_to_project, assumptions
  - [x] Return: yearly projections with revenue, expenses, net_position
  - [x] Validate input ranges (growth: 0-10%, inflation: 0-15%, years: 1-50)
- [x] Add API documentation (auto-generated Swagger/OpenAPI)

### Frontend Prototype
- [x] Create basic HTML/JavaScript frontend
  - [x] Input form for growth assumptions
  - [x] Fetch API integration to backend
  - [x] Simple line chart (Chart.js) showing revenue vs expenses
  - [x] Display "Fiscal Cliff Year" (first year with deficit)

### Testing & Validation
- [x] Unit tests for projection calculations (pytest)
- [x] Integration test for `/project` endpoint
- [ ] Manual validation: Compare output to Excel model
- [x] **Deliverable:** Working demo with hardcoded test data

---

## 📋 Phase 2: Data Persistence Layer (Weeks 3-4)
**Goal:** Handle real county budget data with PostgreSQL

### Database Setup
- [ ] Install PostgreSQL (or Azure Database for PostgreSQL)
- [ ] Create database: `mgspe_db`
- [ ] Set up database migration tool (Alembic)
- [ ] Create initial schema migration

### Schema Implementation
- [ ] Create `districts` table
  ```sql
  - id (PK, UUID)
  - name (VARCHAR, NOT NULL)
  - total_assessed_property_value (NUMERIC)
  - current_millage_rate (NUMERIC)
  - bond_rating (VARCHAR)
  - created_at, updated_at
  ```
- [ ] Create `fiscal_years` table
  ```sql
  - id (PK, UUID)
  - district_id (FK → districts)
  - year (INT, NOT NULL)
  - population_count (INT)
  - total_revenue (NUMERIC)
  - total_expenses (NUMERIC)
  - INDEX on (district_id, year)
  ```
- [ ] Create `capital_triggers` table
  ```sql
  - id (PK, UUID)
  - district_id (FK → districts)
  - name (VARCHAR, NOT NULL)
  - trigger_population (INT)
  - capital_cost (NUMERIC)
  - annual_operating_cost (NUMERIC)
  - is_triggered (BOOLEAN, DEFAULT FALSE)
  - triggered_year (INT, NULLABLE)
  ```
- [ ] Create `scenarios` table
  ```sql
  - id (PK, UUID)
  - user_id (VARCHAR, NOT NULL) -- Azure AD object ID
  - district_id (FK → districts)
  - name (VARCHAR, NOT NULL)
  - assumed_pop_growth (FLOAT)
  - assumed_inflation (FLOAT)
  - assumed_revenue_growth (FLOAT)
  - created_at, updated_at
  ```

### Security - Phase 2
- [ ] **CRITICAL:** Never store database credentials in code
- [ ] Use connection pooling (SQLAlchemy with PostgreSQL)
- [ ] Implement parameterized queries (prevent SQL injection)
- [ ] Set up least-privilege database user (not postgres superuser)
- [ ] Enable SSL/TLS for database connections
- [ ] Add row-level security policies (users can only see their scenarios)
- [ ] Implement audit logging table for all data modifications

### ORM & Data Access
- [ ] Set up SQLAlchemy ORM models
- [ ] Create repository pattern for data access
- [ ] Implement CRUD operations for each table
- [ ] Add database connection health check endpoint

### Layer B: Step-Function Logic
- [ ] Implement capital trigger detection algorithm
  ```python
  # Check if population threshold crossed AND not already triggered
  if projected_pop > trigger.trigger_population and not trigger.is_triggered:
      one_time_expense += trigger.capital_cost
      recurring_expense += trigger.annual_operating_cost
      mark_trigger_as_fired(trigger.id, current_year)
  ```
- [ ] Update projection engine to incorporate trigger checks
- [ ] Add trigger event tracking in API responses
- [ ] Unit tests for trigger logic (edge cases: simultaneous triggers)

### Data Import Tools
- [ ] Create CSV import endpoint (`/api/v1/import/fiscal-data`)
- [ ] Validate CSV schema before import
- [ ] Add data sanitization (prevent injection attacks via CSV)
- [ ] Implement transaction rollback on import failure
- [ ] Create sample CSV template for county staff

### Testing
- [ ] Database migration tests (up/down)
- [ ] Integration tests with test database
- [ ] Test capital trigger firing logic
- [ ] **Deliverable:** System processing real data with capital events

---

## 📋 Phase 3: Intelligence & Security (Weeks 5-6)
**Goal:** Production-ready application with authentication

### Layer C: Tax Calculator
- [ ] Implement solvency fix algorithm
  ```python
  deficit = abs(revenue - expenses)
  value_of_one_mill = total_assessed_value / 1000
  required_millage_hike = deficit / value_of_one_mill
  ```
- [ ] Add to API response: `solvency_alert` object
- [ ] Calculate cumulative tax impact over projection period
- [ ] Unit tests for millage calculations

### Azure AD Integration
- [ ] Register application in Azure AD tenant
- [ ] Configure OAuth 2.0 / OpenID Connect
- [ ] Set up redirect URIs (localhost for dev, production URL)
- [ ] Implement backend token validation
  - [ ] Verify JWT signature
  - [ ] Validate issuer, audience, expiration
  - [ ] Extract user claims (object_id, email, roles)
- [ ] Create authentication middleware for FastAPI
- [ ] Add role-based access control (RBAC)
  - [ ] Roles: `Viewer`, `Analyst`, `Admin`
  - [ ] Admin: Manage districts, triggers
  - [ ] Analyst: Create scenarios, run projections
  - [ ] Viewer: Read-only access

### Security - Phase 3 (CRITICAL)
- [ ] **Authentication:**
  - [ ] All API endpoints require valid JWT (except health check)
  - [ ] Implement token refresh mechanism
  - [ ] Add logout/token revocation endpoint
- [ ] **Authorization:**
  - [ ] Verify user can only access their own scenarios
  - [ ] Implement district-level permissions (multi-tenancy)
  - [ ] Add security headers (HSTS, X-Content-Type-Options, etc.)
- [ ] **Data Protection:**
  - [ ] Encrypt sensitive data at rest (Azure Disk Encryption)
  - [ ] Use HTTPS only (redirect HTTP → HTTPS)
  - [ ] Implement rate limiting (prevent DoS attacks)
  - [ ] Add request size limits (prevent memory exhaustion)
- [ ] **Secrets Management:**
  - [ ] Use Azure Key Vault for secrets (DB password, JWT secret)
  - [ ] Rotate secrets regularly (automated where possible)
  - [ ] Never log secrets or tokens
- [ ] **Compliance:**
  - [ ] Add privacy policy endpoint
  - [ ] Implement data retention policy
  - [ ] Create audit trail for all projections run

### React Frontend Development
- [ ] Initialize Vite + React + TypeScript project
  ```
  frontend/
    ├── src/
    │   ├── components/
    │   ├── services/
    │   ├── hooks/
    │   ├── types/
    │   └── App.tsx
    └── package.json
  ```
- [ ] Install dependencies: React Router, Chart.js, Axios, Azure MSAL
- [ ] Implement Azure AD authentication (MSAL.js library)
  - [ ] Login/logout flows
  - [ ] Automatic token refresh
  - [ ] Protected routes

### Dashboard Components
- [ ] **Control Panel (Left Sidebar):**
  - [ ] Scenario selector dropdown
  - [ ] Population growth slider (0-5%, 0.1% increments)
  - [ ] Inflation slider (0-10%, 0.1% increments)
  - [ ] Revenue growth slider (0-5%, 0.1% increments)
  - [ ] "Run Projection" button
  - [ ] Save/Load scenario buttons
- [ ] **Main Visualization (Center):**
  - [ ] Dual-line chart (Revenue green, Expenses red)
  - [ ] Highlight fiscal cliff year (intersection point)
  - [ ] Tooltips showing exact values on hover
  - [ ] Toggle for inflation-adjusted view
- [ ] **KPI Cards (Top):**
  - [ ] Years until insolvency (countdown)
  - [ ] Projected cumulative deficit ($ value)
  - [ ] Required millage increase (% and absolute mills)
  - [ ] Current vs required tax rate comparison
- [ ] **Triggered Events Panel:**
  - [ ] List capital triggers expected to fire
  - [ ] Year, name, cost breakdown

### Frontend Security
- [ ] Validate all user inputs client-side (defense in depth)
- [ ] Sanitize data before rendering (prevent XSS)
- [ ] Use Content Security Policy headers
- [ ] Store tokens in memory only (not localStorage)
- [ ] Implement automatic session timeout

### Testing
- [ ] Backend: Authentication integration tests
- [ ] Backend: Authorization tests (RBAC enforcement)
- [ ] Frontend: Component unit tests (Jest)
- [ ] Frontend: E2E tests (Playwright/Cypress)
- [ ] Security: OWASP ZAP automated scan
- [ ] **Deliverable:** Fully functional authenticated web app

---

## 📋 Phase 4: Deployment (Week 7)
**Goal:** Production deployment to Azure

### Containerization
- [ ] Create `Dockerfile` for FastAPI backend
  - [ ] Use official Python slim image
  - [ ] Run as non-root user
  - [ ] Multi-stage build (reduce image size)
- [ ] Create `Dockerfile` for React frontend
  - [ ] Build static assets
  - [ ] Serve with nginx
  - [ ] Configure nginx security headers
- [ ] Create `docker-compose.yml` for local development
- [ ] Test containers locally

### Azure Infrastructure Setup
- [ ] Provision Azure Resource Group
- [ ] Create Azure App Service Plan (Linux)
- [ ] Deploy backend to App Service
- [ ] Deploy frontend to Azure Static Web Apps or App Service
- [ ] Provision Azure Database for PostgreSQL (Flexible Server)
  - [ ] Enable automatic backups
  - [ ] Configure firewall rules (allow only App Service)
  - [ ] Enable SSL enforcement
- [ ] Set up Azure Key Vault
  - [ ] Store database connection string
  - [ ] Store JWT secret key
  - [ ] Grant App Service managed identity access

### CI/CD Pipeline
- [ ] Create GitHub repository (private)
- [ ] Set up GitHub Actions workflows:
  - [ ] `.github/workflows/backend-ci.yml`
    - [ ] Run pytest on every PR
    - [ ] Run security linters (bandit, safety)
    - [ ] Build Docker image
  - [ ] `.github/workflows/frontend-ci.yml`
    - [ ] Run TypeScript type checks
    - [ ] Run ESLint
    - [ ] Build production bundle
  - [ ] `.github/workflows/deploy.yml`
    - [ ] Deploy to Azure on merge to `main`
    - [ ] Run smoke tests post-deployment
- [ ] Set up branch protection rules (require PR reviews)

### Security - Phase 4
- [ ] Configure Azure Application Gateway with WAF
- [ ] Enable Azure DDoS Protection
- [ ] Set up Azure Monitor alerts (suspicious activity)
- [ ] Configure backup and disaster recovery
- [ ] Implement blue-green deployment strategy
- [ ] Create incident response plan
- [ ] Schedule penetration testing

### Monitoring & Observability
- [ ] Set up Application Insights
  - [ ] Backend performance monitoring
  - [ ] Frontend error tracking
  - [ ] Custom telemetry for projection calculations
- [ ] Configure log aggregation (Azure Log Analytics)
- [ ] Create dashboards for:
  - [ ] API response times
  - [ ] Error rates
  - [ ] User activity (projections run per day)
- [ ] Set up alerts for:
  - [ ] API downtime
  - [ ] Database connection failures
  - [ ] High error rates

### User Acceptance Testing
- [ ] Create test scenarios with county finance team
- [ ] Validate millage calculations against manual spreadsheets
- [ ] Test with real historical budget data
- [ ] Gather feedback on UI/UX
- [ ] Create user documentation/training materials

### Go-Live Checklist
- [ ] ✅ All security scans passed (no critical vulnerabilities)
- [ ] ✅ Azure AD permissions configured correctly
- [ ] ✅ Database backups automated and tested
- [ ] ✅ SSL certificates valid and auto-renewing
- [ ] ✅ Monitoring and alerts operational
- [ ] ✅ User accounts created for county staff
- [ ] ✅ Training session completed
- [ ] **Deliverable:** Live production application

---

## 🔒 Security Checklist (Cross-Phase)
### Development
- [x] Code stored in private repository
- [ ] Secrets never committed to version control
- [ ] Dependency vulnerability scanning enabled
- [ ] Security code reviews for all PRs

### Authentication & Authorization
- [ ] Multi-factor authentication enforced for Azure AD
- [ ] Principle of least privilege applied to all roles
- [ ] Session timeouts configured (15 min idle, 8 hr max)
- [ ] Password policies enforced via Azure AD

### Data Security
- [ ] All data encrypted in transit (TLS 1.2+)
- [ ] Sensitive data encrypted at rest
- [ ] Database backups encrypted
- [ ] PII handling complies with regulations

### Infrastructure
- [ ] Network segmentation (database not publicly accessible)
- [ ] Web Application Firewall enabled
- [ ] Regular security patches applied
- [ ] Intrusion detection configured

### Compliance & Auditing
- [ ] All API calls logged with user context
- [ ] Audit logs immutable and retained per policy
- [ ] Privacy policy published
- [ ] Data breach response plan documented

---

## 📦 Future Enhancements (Post-Launch)
- [ ] Bond amortization calculator
  - [ ] Generate debt service schedules when trigger fires
  - [ ] Model bond refinancing scenarios
- [ ] Department-level granularity
  - [ ] Break down expenses by Police, Fire, Schools, etc.
  - [ ] Identify which department drives deficit
- [ ] PDF report generation
  - [ ] Export "Board Packet" for County Commission
  - [ ] Include charts, assumptions, recommendations
- [ ] Historical trend analysis
  - [ ] Compare projections to actual outcomes
  - [ ] Refine growth assumptions using ML
- [ ] Multi-district comparison
  - [ ] Benchmark against peer counties
  - [ ] Identify best practices

---

## 🎓 Resources & References
- [FastAPI Security Best Practices](https://fastapi.tiangolo.com/tutorial/security/)
- [Azure AD OAuth 2.0 Flow](https://learn.microsoft.com/en-us/azure/active-directory/develop/v2-oauth2-auth-code-flow)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Azure Security Baseline](https://learn.microsoft.com/en-us/security/benchmark/azure/)
- [PostgreSQL Security Hardening](https://www.postgresql.org/docs/current/security.html)

---

## 📝 Notes
- **Risk Register:** Track security incidents and mitigations
- **Change Log:** Document all production deployments
- **Lessons Learned:** Update after each phase completion

---

*Last Updated: February 5, 2026*  
*Project Lead: [Your Name]*  
*Security Contact: [Security Team Email]*
