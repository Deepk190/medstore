I updated the project with purchases/sales endpoints, PDF invoice generator, seed script, and packaging notes.

Next steps on your machine:
1) Pull the latest changes
   git pull origin main

2) Run seed (with your DATABASE_URL set in backend/.env):
   .\.venv\Scripts\Activate.ps1
   python backend/seed.py

3) Start the backend and test endpoints:
   uvicorn backend.main:app --reload

4) Use POST /sales to create sales and GET /invoices/{sale_id}/pdf to download invoice.

If you want, I can now add a simple React page to create purchases and sales from the UI. Reply "UI for sales" to request that.
