# MedStore - Inventory Management for Medical Store

This is a starter project for an offline desktop Inventory Management System for a medical store using:

- FastAPI (Python) backend (PostgreSQL)
- React frontend
- Electron wrapper for desktop

This repository contains a minimal scaffold so you can run the app in development on Windows. It is intended as an MVP: products, batches, purchases, sales, suppliers, expiry checks, product images, backups.

IMPORTANT: This scaffold assumes you have PostgreSQL installed and running locally. If you prefer a single-file offline app, consider using SQLite and adjusting DATABASE_URL accordingly.

Quickstart (Windows)

1. Clone the repo

   git clone https://github.com/Deepk190/medstore.git
   cd medstore

2. Backend (Python)

   - Create and activate a virtualenv
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1

   - Install dependencies
     pip install -r backend/requirements.txt

   - Create a PostgreSQL database and user (example):
     -- in psql or pgAdmin
     CREATE ROLE meduser WITH LOGIN PASSWORD 'medpass';
     CREATE DATABASE medstore OWNER meduser;
     GRANT ALL PRIVILEGES ON DATABASE medstore TO meduser;

   - Copy and edit backend/.env.example to backend/.env and set your DATABASE_URL

   - Run the backend in dev
     uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000

   - Open API docs: http://127.0.0.1:8000/docs

3. Frontend (React)

   - Install and run the frontend
     cd frontend
     npm install
     npm start

   - The dev server runs at http://localhost:3000 and talks to the backend at http://127.0.0.1:8000

4. Electron (dev)

   - From repo root, install dev dependencies
     npm install

   - Start all services in dev (this runs backend, frontend dev server and electron):
     npm run dev

Files included
- backend/ - FastAPI backend code and requirements
- frontend/ - Minimal React app (Product list + forms)
- electron/ - Electron main process file
- README.md - this file
- .gitignore, LICENSE (MIT)

License
- MIT

