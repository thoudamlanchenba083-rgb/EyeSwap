# GlassSwap
Exchange, buy or donate second-hand spectacles, matched by prescription and location.

Needs Python 3.10+ and Node 20+.

## Backend (terminal 1)
    cd backend
    python -m venv venv
    venv\Scripts\activate          # Windows (cmd/PowerShell)
    source venv/bin/activate       # macOS/Linux
    pip install -r requirements.txt
    copy .env.example .env         # macOS/Linux: cp .env.example .env
    python manage.py runserver

## Frontend (terminal 2)
    cd frontend
    npm install
    copy .env.example .env         # macOS/Linux: cp .env.example .env
    npm run dev

Open http://localhost:5173
