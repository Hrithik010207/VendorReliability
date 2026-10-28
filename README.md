# VendorIQ — Vendor Reliability Intelligence & Procurement Risk Management Platform

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Angular-DD0031?style=for-the-badge&logo=angular&logoColor=white" alt="Angular" />
  <img src="https://img.shields.io/badge/Python_3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Redis" />
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge" alt="License" />
</p>

<p align="center">
  <b>Vendor reliability intelligence, procurement risk monitoring, supplier scorecards, and compliance tracking for modern enterprise operations.</b>
</p>

---

## Overview

VendorIQ is a procurement and supplier intelligence platform designed to help organizations monitor supplier health, reduce operational risk, and improve buying decisions across procurement, finance, and supply chain functions.

The system combines vendor onboarding, purchasing workflows, performance tracking, compliance monitoring, risk scoring, and notification automation into a single operational control center.

---

## Why this platform matters

- Helps identify high-risk vendors before they disrupt production or deliveries.
- Standardizes vendor onboarding and qualification workflows.
- Improves purchase order visibility and approval efficiency.
- Tracks supplier quality, delivery behavior, and contract adherence.
- Provides executive dashboards for risk, spend, and compliance monitoring.
- Automates alerts for contract expiries, late deliveries, or policy breaches.

---

## Target users

- Procurement managers
- Supply chain teams
- Finance and compliance officers
- Auditors
- Admins and system owners
- Vendors and suppliers

---

## Architecture overview

```mermaid
flowchart LR
    subgraph Users[User Roles]
        A[Administrator]
        B[Procurement Manager]
        C[Supply Chain Manager]
        D[Finance Officer]
        E[Vendor]
        F[Auditor]
    end

    subgraph Frontend[Frontend Layer]
        FE[Angular Application\nDashboards, POs, Scorecards, Contracts]
    end

    subgraph Gateway[API Layer]
        API[FastAPI Services\nAuth, Vendor, Procurement, Risk, Reports]
        G[Security / JWT / Routing / Rate Limits]
    end

    subgraph Data[Data & Processing Layer]
        DB[(PostgreSQL)]
        CACHE[(Redis)]
        MQ[Celery / Worker Queue]
        S3[(Object Storage)]
    end

    subgraph External[External Integrations]
        MAIL[SMTP Email]
        SMS[Twilio SMS]
        PUSH[Push Notifications]
        ERP[ERP / Finance Systems]
    end

    A --> FE
    B --> FE
    C --> FE
    D --> FE
    E --> FE
    F --> FE

    FE --> G
    G --> API

    API --> DB
    API --> CACHE
    API --> S3
    API --> MQ
    MQ --> MAIL
    MQ --> SMS
    MQ --> PUSH
    MQ --> ERP
```

This architecture separates the presentation layer, business services, background processing, and external integrations to keep the platform scalable and easy to operate.

---

## End-to-end procurement flow

```mermaid
sequenceDiagram
    autonumber
    actor Buyer as Procurement Team
    actor Vendor as Supplier
    participant UI as Angular UI
    participant API as FastAPI API
    participant DB as PostgreSQL
    participant Worker as Celery Worker

    Buyer->>UI: Register vendor / submit request
    UI->>API: POST /vendors or /procurement
    API->>DB: Save vendor profile and request
    API-->>UI: Validation and acknowledgment

    Buyer->>UI: Approve requisition / create PO
    UI->>API: Create purchase order
    API->>DB: Store PO, timeline, status
    API->>Worker: Trigger score and alert jobs

    Worker->>API: Recalculate vendor reliability index
    API->>DB: Update score and risk tier
    API-->>UI: Refresh dashboard and notifications

    Vendor-->>UI: Upload documents / update status
    UI->>API: Submit compliance and delivery updates
    API->>DB: Save updates and audit trail
    API-->>Buyer: Alert if risk threshold is reached
```

---

## Core modules and features

### 1. Vendor management
- Vendor onboarding and approval workflow
- Supplier classification and category tracking
- Status lifecycle: pending, active, under review, suspended
- Document and certificate management

### 2. Procurement and purchase orders
- Request creation and approval hierarchy
- Purchase order generation and lifecycle tracking
- Delivery and invoice matching
- Budget and cost visibility

### 3. Vendor performance monitoring
- On-time delivery analysis
- Quality and defect tracking
- Responsiveness and issue resolution metrics
- Supplier scorecards

### 4. Reliability intelligence
- Weighted reliability index model
- Risk classification based on score thresholds
- Early warnings for suppliers trending downward
- Supplier recommendation support for sourcing teams

### 5. Compliance and contracts
- Contract repository management
- Expiry tracking and renewal reminders
- Insurance, certification, and SLA monitoring
- Audit logs and traceability

### 6. Notifications and reporting
- In-app notifications
- Email and SMS alerts
- PDF and Excel exports
- Dashboard analytics for procurement and executive leadership

---

## Vendor reliability scoring model

The platform can rank suppliers using a weighted reliability model such as:

VRI = (wD × SD) + (wQ × SQ) + (wK × SK) + (wC × SC) + (wP × SP) + (wR × SR)

Where:

- SD = Delivery performance
- SQ = Quality performance
- SK = Contract / compliance adherence
- SC = Communication efficiency
- SP = Purchase history and scale
- SR = Resolution speed and issue handling

Typical tiers:

- Tier 1: Preferred — VRI ≥ 90
- Tier 2: Standard — 75 ≤ VRI < 90
- Tier 3: Conditional — 60 ≤ VRI < 75
- Tier 4: At Risk — VRI < 60

---

## Technology stack

```text
Frontend:        Angular | TypeScript | RxJS | Angular Material
Backend:         Python | FastAPI | Uvicorn | Pydantic | SQLAlchemy
Async jobs:      Celery | Redis
Database:        PostgreSQL
Storage:         S3-compatible object storage
Notifications:   SMTP | Twilio SMS | Push services
DevOps:          Docker | Docker Compose | Nginx | GitHub Actions
```

---

## Recommended project layout

```text
vendor-reliability/
├── README.md
├── LICENSE
├── backend/
│   ├── app/
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── nginx.conf
└── .env.example
```

This is a recommended monorepo structure for a production-ready setup. Adjust it to match the actual repository layout as the project evolves.

---

## Setup guide

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker and Docker Compose (optional but recommended)

### Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend setup

```bash
cd frontend
npm install
npm start
```

### Docker deployment

```bash
docker-compose up --build
```

The services can then be accessed through the configured ports for the API, frontend, database, and Redis cache.

---

## Example API surface

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| GET | `/api/v1/vendors` | List vendors and filters |
| POST | `/api/v1/vendors` | Create a vendor record |
| GET | `/api/v1/vendors/{id}/reliability` | Get reliability score and risk tier |
| POST | `/api/v1/procurement/requests` | Create a procurement request |
| POST | `/api/v1/purchase-orders` | Create a purchase order |
| PATCH | `/api/v1/purchase-orders/{id}/status` | Update order status |
| GET | `/api/v1/contracts` | View contract and renewal information |
| POST | `/api/v1/reports/export` | Trigger report generation |

---

## Benefits

- Faster decision-making for supplier selection and sourcing
- Better monitoring of contract and delivery risk
- Reduced dependency on manual supplier spreadsheets
- Greater operational transparency across teams
- Stronger audit readiness and regulatory traceability

---

## License

This project is licensed under the MIT License. See the `LICENSE` file for full details.

---

<p align="center">
  Built for resilient, data-driven procurement and vendor operations.
</p>
