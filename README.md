# 📈 Daily Market News – Django + DRF + Celery + Next.js Application

A full-stack market tracking application that fetches real-time and historical market data from different fields (stock market, crypto currencies, plain currencies, but now realised only crypto functionality).
This repository contains the **backend** (Django + DRF + Celery). The **frontend** is a separate repository built with Next.js + TypeScript + RTK Query + TailwindCSS.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Tech Stack](#tech-stack)
- [Main Features](#main-features)
  - [Backend Features](#backend-features)
  - [Frontend Features (overview)](#frontend-features-overview)
- [Quick Start](#quick-start)
  - [Backend (this repo)](#backend-this-repo)
  - [Frontend (separate repo)](#frontend-separate-repo)

---

## Project Overview
### Crypto market
Application once a week pulls info about all available crypto currencies (name, id, metadata) and store it in DB (it stores only first three coins for each unique first symbol in the name, because of API limitations for free plan)

CryptoTracker periodically pulls data from CoinGecko and stores price histories for coins:  
- **24-hour history** sampled at **5-minute** intervals  
- **365-day history** sampled at **1-day** intervals

Authentication is JWT based (access + refresh). Email confirmation and password reset use **custom tokens** (so you can throttle issuance and show remaining token lifetime). Celery handles periodic fetching, token cleanup, and other scheduled jobs.

Frontend (separate repo) shows user flows (register/login/confirm/forgot password/profile/favorites) and interactive charts for favorite coins with ranges: **24h, 1m, 3m, 6m, 1y**. UI is responsive and A11y-friendly.

---

## Tech Stack

**Backend**
- Python 3.x  
- Django  
- Django REST Framework  
- djangorestframework-simplejwt
- Celery  
- Redis (broker & optionally result backend)  
- PostgreSQL  
- Docker & docker-compose

**Frontend (separate)**
- Next.js (React)  
- TypeScript  
- Redux Toolkit Query (RTK Query)  
- TailwindCSS  

---

## Main Features

### Backend Features
- JWT authentication (access + refresh tokens)  
- Custom email confirmation tokens (with throttle & TTL)  
- Custom password reset tokens (with throttle & TTL)  
- Celery tasks for:
  - Fetching coin list from CoinGecko  
  - Fetching 24h price history (5-min intervals) for tracked coins  
  - Fetching 365d price history (daily intervals)  
  - Cleaning up expired tokens / old data  
- User profiles with editable fields  
- Favorites management (per user) — favorites drive fronted charts  
- Dockerized for local development & deployment

### Frontend Features (overview)
- Auth flows: register, login, email confirm, forgot password  
- Profile edit screen  
- Favorites management UI  
- Chart view with selectable ranges (24h, 1m, 3m, 6m, 1y)  
- Responsive across desktop/tablet/mobile  
- Accessibility considerations (keyboard nav, ARIA, screen reader compatibility)

---

## Quick Start

### Backend (this repo)

> Prerequisites: Docker & docker-compose installed.

1. Clone backend repo:
```bash
git clone https://github.com/alexhrabovyi/daily_market_news
cd daily_market_news/daily_market_news
```

2. Create and fill in .env file (as an example you can use .env.example).
For obtaining COINGECKO_API_KEY you need to register at [CoinGecko](https://www.coingecko.com/)
(that's absolutely free) and then you can find it at your dev dashboard [Dashboard](https://www.coingecko.com/en/developers/dashboard).

3. Run using Docker Compose
```bash
docker-compose up --build
```

This will start:
- Django backend
- PostgreSQL
- Redis (Celery broker)
- Celery worker
- Celery beat scheduler

Backend will be available at: http://127.0.0.1:8000/

### Frontend (separate repo)
1. Clone the frontend repo
```bash
git clone https://github.com/alexhrabovyi/daily_market_news_fe
cd daily_market_news_fe/
```
2. Install dependencies
```bash
npm install --force
```

3. Run development server
```bash
npm run dev
```

Frontend will be available at: http://127.0.0.1:5371/
