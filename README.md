# 🏢 VendorIQ — Vendor Reliability Intelligence & Procurement Risk Management Platform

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
  <b>An enterprise-grade, data-driven platform to evaluate vendor reliability, mitigate supply-chain disruption, enforce contract compliance, and streamline procurement lifecycles.</b>
</p>

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Target Industries](#-target-industries)
- [Key Features & Modules](#-key-features--modules)
- [System Architecture](#-system-architecture)
- [Reliability Scoring Engine](#-reliability-scoring-engine)
- [Technology Stack](#-technology-stack)
- [Project Directory Structure](#-project-directory-structure)
- [Quickstart & Local Installation](#-quickstart--local-installation)
  - [Prerequisites](#prerequisites)
  - [Backend Setup (FastAPI)](#1-backend-setup-fastapi)
  - [Frontend Setup (Angular)](#2-frontend-setup-angular)
  - [Docker Compose (Recommended)](#3-docker-compose-deployment)
- [Environment Configuration](#-environment-configuration)
- [Core API Routes](#-core-api-routes)
- [Performance Benchmarks & SLAs](#-performance-benchmarks--slas)
- [Project Milestones & Roadmap](#-project-milestones--roadmap)
- [Contributing & License](#-contributing--license)

---

## 📖 Overview

**VendorIQ** is a full-stack enterprise procurement intelligence and vendor risk management system built with **FastAPI** and **Angular**. In complex enterprise supply chains, supplier failure leads to downtime, financial leakage, and compliance breaches. 

VendorIQ centralizes vendor onboarding, lifecycle tracking, automated purchase order approvals, dynamic reliability scoring, contract audit trails, and multi-channel notification alerts into a single source of truth.

---

## 🏭 Target Industries

- **Manufacturing & Heavy Industry**: Monitor raw material supply continuity and delivery lead-time precision.
- **Retail & E-Commerce**: Manage vendor catalogs, supplier SLA fulfillments, and purchase orders.
- **Logistics & Freight**: Measure carrier transit reliability, turnaround benchmarks, and contract fidelity.
- **Healthcare & Pharmaceuticals**: Track certified suppliers, expiry of regulatory credentials, and compliance.
- **Construction & Infrastructure**: Streamline multi-tier equipment, subcontractor, and material vendors.
- **Enterprise Procurement**: Centralize vendor auditing, multi-role approvals, and risk mitigation.

---

## 🧩 Key Features & Modules

### 1. User Authentication & Role-Based Access Control (RBAC)
- Secure authentication via **OAuth2 & JWT token rotation**.
- Multi-tier role permissions:
  - 👑 **Administrator**: Full system config, user control, audit logs, and global parameters.
  - 📦 **Procurement Manager**: Order lifecycle creation, purchase approvals, vendor assignment.
  - 🔄 **Supply Chain Manager**: Delivery tracking, logistics sync, bottleneck resolution.
  - 🏢 **Vendor**: Self-service portal for catalog, orders, shipping updates, and invoicing.
  - 💳 **Finance Officer**: Invoice verification, payment milestone tracking, budget alignment.
  - 🛡️ **Auditor**: Read-only oversight across compliance logs, contracts, and scoring history.

### 2. Vendor Lifecycle Management
- Self-registration with document upload and tiered approval workflows.
- Granular categorization: *Raw Material Suppliers, Equipment Vendors, IT Vendors, Service Providers, Logistics Partners, Maintenance Vendors*.
- Real-time status states: `Active`, `Under Review`, `Suspended`, `Blacklisted`.

### 3. Procurement & Purchase Order (PO) Management
- End-to-end procurement requests with approval workflows.
- PO lifecycle transitions: `Pending` ➔ `Approved` ➔ `Ordered` ➔ `Delivered` ➔ `Completed` / `Cancelled`.
- Itemized invoicing, delivery milestones, and historical cost tracking.

### 4. Vendor Performance & Operational Analytics
- Tracks **On-Time Delivery Rate**, **Defect/Quality Index**, **Communication Response Latency**, and **Issue Resolution Velocity**.
- Dynamic supplier tier ranking (Tier 1 Preferred, Tier 2 Approved, Tier 3 Conditional, At-Risk).

### 5. Algorithmic Vendor Reliability Scoring
- Automated weighted scoring engine synthesizing multi-dimensional operational metrics.
- Trend forecasting to identify supplier degradation before critical failures occur.

### 6. Contract & Regulatory Compliance
- Digital contract repository with version control and automated expiration alerts.
- Compliance badge tracking (ISO certifications, tax certificates, NDAs, SLA agreements).

### 7. Communication & Alerting System
- Real-time internal/vendor contextual discussion threads attached to purchase orders.
- Multi-channel notification pipeline via **SMTP Email**, **Twilio SMS**, and **Firebase Cloud Messaging (FCM)**.

### 8. Analytics, Reporting & Export Engine
- Role-tailored dashboards powered by **Chart.js**.
- One-click asynchronous export to **PDF** and **Excel (.xlsx)**.

---

## 🏛️ System Architecture

```mermaid
flowchart TB
    subgraph Clients["Presentation Layer (Angular + Angular Material)"]
        UI_Admin["Admin Dashboard"]
        UI_Proc["Procurement Workspace"]
        UI_Vendor["Vendor Self-Service"]
        UI_Reports["Analytics & Reports"]
    end

    subgraph Gateway["API Gateway / Reverse Proxy (Nginx)"]
        GW["Rate Limiting | CORS | SSL Termination | Request Routing"]
    end

    subgraph Backend["FastAPI Microservices / Core Application"]
        AuthSvc["Auth & RBAC Service (JWT/OAuth2)"]
        VendorSvc["Vendor Lifecycle Service"]
        ProcSvc["Procurement & PO Engine"]
        RelScore["Reliability Scoring Engine"]
        ContractSvc["Contract & Compliance Service"]
        CommSvc["Communication & Chat Service"]
        ReportSvc["Reporting & Export Service (WeasyPrint/Pandas)"]
    end

    subgraph AsyncBroker["Message Broker & Task Queue"]
        Celery["Celery Workers"]
        RedisQueue[("Redis Queue / Cache")]
    end

    subgraph Storage["Persistence & Data Layer"]
        Postgres[("PostgreSQL (Relational Core)")]
        S3[("AWS S3 / File Storage")]
        AuditLog[("Elasticsearch / Audit Log")]
    end

    subgraph External["Third-Party Integrations"]
        Twilio["Twilio SMS Gateway"]
        SMTP["SMTP Mail Server"]
        FCM["Firebase Notifications"]
    end

    Clients -->|HTTPS / REST / WSS| GW
    GW --> Backend
    Backend --> Postgres
    Backend --> RedisQueue
    RedisQueue --> Celery
    Celery --> External
    ContractSvc --> S3
    ReportSvc --> S3
    RelScore --> Postgres
