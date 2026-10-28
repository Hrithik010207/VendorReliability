# VendorIQ: Vendor Reliability Intelligence & Procurement Risk Management Platform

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
  <b>Internship Project | Academic-Style Technical Documentation</b>
</p>

---

## 1. Executive Summary

VendorIQ is a smart vendor intelligence and procurement risk management platform designed to help organizations monitor supplier reliability, track procurement performance, identify risky vendors, and reduce business disruption caused by weak supplier performance.

This internship project was developed as a practical solution to a very real operational problem: many organizations still depend on fragmented spreadsheets, delayed supplier communication, and manual monitoring systems. Such approaches make it difficult to evaluate supplier consistency, track contract compliance, or identify early warning signs before a supplier causes cost, quality, or delivery issues.

VendorIQ addresses this problem by combining:

- Supplier onboarding and lifecycle management
- Procurement workflow tracking
- Purchase order visibility
- Reliability score calculation
- Compliance monitoring
- Risk alerts and reporting

The goal of the system is not only to manage vendors but to provide actionable insight for decision-making in procurement and supply chain operations.

---

## 2. Problem Statement

In many organizations, supplier performance is tracked manually, inconsistently, and in isolated systems. This leads to:

- poor visibility into vendor reliability
- delayed detection of non-performance
- difficulty in performance comparison across vendors
- risk of supply chain disruption
- weak compliance monitoring
- delays in contract renewals and escalation decisions

A software-based solution is therefore necessary to create a unified, data-driven view of supplier health and procurement performance.

---

## 3. Project Motivation

The idea for VendorIQ emerged from the need to combine enterprise procurement practice with intelligent, real-time decision support.

During the internship, the focus was to design a system that helps organizations:

- assess suppliers continuously instead of only during onboarding
- identify high-risk vendors before they impact operations
- reduce manual monitoring effort
- support better sourcing and purchasing decisions
- establish transparency across departments

This is especially relevant in industries such as manufacturing, retail, healthcare, logistics, and infrastructure, where supplier reliability directly affects business continuity.

---

## 4. Objectives

The core objectives of the project are:

1. To build a vendor management dashboard for monitoring supplier profiles and activity.
2. To create a procurement workflow for requests, approvals, and purchase orders.
3. To implement a scoring model that measures vendor reliability over time.
4. To visualize risk severity using supplier performance indicators.
5. To automate notifications for contract expiry, delivery delays, and policy breaches.
6. To make the platform scalable and suitable for enterprise-style operations.

---

## 5. Scope of the Project

The project covers the following functional areas:

- Vendor registration and management
- Categorization of suppliers
- Purchase requisitions and PO workflow
- Supplier performance evaluation
- Reliability score and risk tier calculation
- Contract and compliance tracking
- Notification system
- Reporting and dashboard insights

The implementation focuses on a full-stack architecture using Angular for the frontend and FastAPI for the backend, with PostgreSQL as the primary database and Redis for cache/queue operations.

---

## 6. System Architecture

```mermaid
flowchart TB
    classDef user fill:#E3F2FD,stroke:#1565C0,color:#0D47A1,stroke-width:2px;
    classDef frontend fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20,stroke-width:2px;
    classDef api fill:#FFF3E0,stroke:#EF6C00,color:#E65100,stroke-width:2px;
    classDef db fill:#F3E5F5,stroke:#6A1B9A,color:#4A148C,stroke-width:2px;
    classDef job fill:#FCE4EC,stroke:#C2185B,color:#880E4F,stroke-width:2px;
    classDef ext fill:#ECEFF1,stroke:#455A64,color:#263238,stroke-width:2px;

    U1[Procurement Manager]:::user
    U2[Supply Chain Team]:::user
    U3[Finance Officer]:::user
    U4[Auditor]:::user
    U5[Vendor]:::user

    FE[Angular Frontend\nDashboards, Forms, Reports]:::frontend
    API[FastAPI Services\nAuth, Vendors, PO, Risk, Contracts]:::api
    DB[(PostgreSQL\nRelational Store)]:::db
    CACHE[(Redis\nCache & Queue)]:::db
    JOB[Celery Workers\nAlerts, Reports, Scoring]:::job
    MAIL[SMTP Email]:::ext
    SMS[Twilio SMS]:::ext
    PUSH[Push Notifications]:::ext
    ERP[ERP / Finance Connector]:::ext

    U1 --> FE
    U2 --> FE
    U3 --> FE
    U4 --> FE
    U5 --> FE

    FE --> API
    API --> DB
    API --> CACHE
    API --> JOB
    JOB --> MAIL
    JOB --> SMS
    JOB --> PUSH
    JOB --> ERP
```

### Architectural Interpretation

The platform follows a layered architecture where:

- the frontend handles user interaction and dashboard rendering
- the backend exposes APIs for operational logic and domain services
- PostgreSQL stores transactional and historical data
- Redis supports quick cache access and queue-based background work
- Celery workers process time-consuming tasks such as scoring, reporting, and notifications

This design improves modularity, scalability, and maintainability.

---

## 7. End-to-End Business Workflow

```mermaid
sequenceDiagram
    autonumber
    actor User as Procurement User
    participant FE as Angular UI
    participant API as FastAPI API
    participant DB as PostgreSQL
    participant Job as Celery Worker

    User->>FE: Enters supplier details / request
    FE->>API: POST /vendors or /procurement
    API->>DB: Save vendor and request record
    API-->>FE: Confirmation and status update

    User->>FE: Approve requisition / create PO
    FE->>API: POST /purchase-orders
    API->>DB: Insert PO and timeline data
    API->>Job: Trigger reliability & alert jobs

    Job->>DB: Recalculate metrics and risk tier
    DB-->>API: Updated score and status
    API-->>FE: Dashboard refresh + alert notification

    User-->>FE: Review risk warning and supplier actions
```

This flow captures the primary operational cycle of the project: vendor intake → request approval → purchase order processing → scoring → alerting.

---

## 8. Core Functional Modules

### 8.1 Vendor Management Module

This module manages the complete supplier lifecycle, including:

- onboarding new vendors
- categorizing supplier types
- tracking their approval status
- storing compliance documents and certifications
- updating supplier profile details

### 8.2 Procurement & Purchase Order Module

This module supports the procurement process by allowing users to:

- create requisitions
- approve purchase requests
- issue purchase orders
- track order status and delivery progress
- manage supplier communication tied to orders

### 8.3 Performance Monitoring Module

The performance module records and analyzes:

- on-time delivery rate
- defect and quality issues
- response time to requests
- issue resolution time
- historical vendor behavior

### 8.4 Reliability Intelligence Module

This is the primary analytical engine of the system. It calculates a reliability index by combining multiple supplier indicators into one weighted score.

### 8.5 Compliance and Contract Module

This module enables users to:

- maintain contract documents
- track renewal deadlines
- monitor compliance records
- trigger alerts before expiration

### 8.6 Alerts and Reports Module

The reporting module supports:

- dashboard analytics
- PDF/Excel export
- supplier scorecards
- procurement summaries
- audit-oriented views

---

## 9. Vendor Reliability Scoring Model

The system evaluates vendors using a weighted scoring formula. A simplified version is shown below:

VRI = (wD × SD) + (wQ × SQ) + (wK × SK) + (wC × SC) + (wP × SP) + (wR × SR)

Where:

- SD = Delivery performance
- SQ = Quality performance
- SK = Contract compliance
- SC = Communication efficiency
- SP = Purchase history and scale
- SR = Issue resolution performance

### Risk Tiers

| Risk Tier | Range | Meaning |
| :--- | :---: | :--- |
| Preferred | VRI ≥ 90 | Strong supplier health and low operational risk |
| Standard | 75 ≤ VRI < 90 | Acceptable performance with normal monitoring |
| Conditional | 60 ≤ VRI < 75 | Requires review and closer management |
| At Risk | VRI < 60 | High-risk supplier; immediate action recommended |

This scoring helps decision-makers identify which vendors deserve more attention and which suppliers are stable enough for strategic sourcing.

---

## 10. Methodology

The project followed a structured software development approach:

1. Requirement analysis of supplier and procurement operations
2. Domain modeling for vendors, purchase orders, contracts, and notifications
3. Database design for relationships, audit logs, and transactional data
4. Backend API development using FastAPI
5. Frontend implementation using Angular
6. Integration of risk scoring logic and alerting services
7. Testing of core modules and validation of business flows
8. Documentation and deployment preparation

This methodology ensured the project was not just feature-rich but also logically organized and implementable.

---

## 11. Technology Stack

```text
Frontend:        Angular | TypeScript | RxJS | Angular Material
Backend:         Python | FastAPI | Uvicorn | Pydantic | SQLAlchemy
Background Jobs: Celery | Redis
Database:        PostgreSQL
Storage:         S3-compatible object storage
Notifications:   SMTP Email | Twilio SMS | Push Services
DevOps:          Docker | Docker Compose | Nginx | GitHub Actions
```

---

## 12. Learning Outcomes

This internship project helped improve both technical and professional understanding in the following areas:

- full-stack application development
- API design and integration
- database modeling and relational design
- risk-driven decision support systems
- business process mapping in procurement workflows
- dashboard and report design
- project documentation and technical communication

It also gave practical exposure to how software engineering can solve operational problems in real business environments.

---

## 13. Challenges Faced

Some of the major challenges encountered during the development were:

- aligning business requirements with system design
- designing a reliable and explainable scoring model
- handling data consistency across vendor, PO, and compliance records
- creating clean dashboard logic for role-based access
- balancing performance and maintainability in a growing system

These challenges were addressed through modular design, layered architecture, and iterative improvement.

---

## 14. Future Enhancements

The project can be extended in the following directions:

- AI-based supplier risk prediction
- advanced anomaly detection for delivery and quality patterns
- role-based dashboards for executives, managers, and vendors
- ERP integrations for real enterprise workflows
- multilingual vendor collaboration portals
- predictive analytics for contract renewal and spend optimization

These enhancements would transform VendorIQ from a useful management platform into a more intelligent business intelligence system.

---

## 15. Project Structure

```text
VendorReliability/
├── README.md
├── LICENSE
├── backend/
│   ├── app/
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── main.py
├── frontend/
│   ├── src/
│   ├── package.json
│   ├── angular.json
│   └── Dockerfile
├── docker-compose.yml
├── nginx.conf
├── .env.example
└── docs/
```

---

## 16. Setup and Run Guide

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

### Docker Deployment

```bash
docker-compose up --build
```

---

## 17. Impact and Business Value

VendorIQ provides practical value to organizations by:

- improving supplier monitoring
- reducing risk from unreliable vendors
- speeding up procurement decisions
- creating better visibility into operational risk
- strengthening audit and compliance readiness

In a business context, this means improved resilience, lower procurement risk, and better governance.

---

## 18. Conclusion

VendorIQ is a meaningful internship project that demonstrates how software engineering can solve real-world procurement and supplier risk challenges. It combines a practical business problem with a modern full-stack solution and highlights the value of intelligent systems in enterprise operations.

The project not only focuses on system functionality but also emphasizes decision support, operational transparency, and scalability. It is a strong example of how technology can be used to improve supply chain performance and reduce operational uncertainty.

---

## 19. License

This project is licensed under the MIT License. See the `LICENSE` file for complete terms.

---

<p align="center">
  <b>Built for resilient, data-driven procurement and supplier intelligence.</b>
</p>
