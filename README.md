# Smart Veterinary Healthcare and Management System

A modular full-stack veterinary healthcare SaaS prototype with role-based access, pet and appointment workflows, medical records, AI-assisted symptom support, and secure APIs.

## Architecture

- **Frontend:** React 19, React Router, responsive CSS.
- **Backend:** Flask REST API, SQLAlchemy ORM, JWT authentication.
- **Database:** MySQL in production; SQLite is the development fallback.
- **AI:** rule-based supported symptom assessment, optional image validation, and documented TensorFlow/Keras CNN training with Grad-CAM.
- **Nearby clinics:** live OpenStreetMap/Overpass search with Nominatim fallback, explicit geolocation, Nagpur default, list/map views, and nearest-distance sorting.

The application separates routes, models, services, middleware, configuration, and UI pages. See [architecture](docs/ARCHITECTURE.md) and [API documentation](docs/API.md).

## Prerequisites

- Python 3.11+ and a virtual environment
- Node.js 20+
- MySQL 8+ (optional for local SQLite development)

## Quick start

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

The API runs at `http://localhost:5000`. With no `DATABASE_URL`, it uses `backend/instance/veterinary_healthcare.db`.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## MySQL setup

Create a database user, then execute `database/schema.sql`. Set `DATABASE_URL` in `backend/.env`:

```text
DATABASE_URL=mysql+pymysql://vet_user:password@localhost:3306/veterinary_healthcare
```

## Admin bootstrap

Admin accounts cannot self-register. Set one-time environment values and run:

```powershell
$env:ADMIN_EMAIL="admin@example.com"
$env:ADMIN_PASSWORD="change-this-long-password"
python seed_admin.py
```

## AI setup

The default symptom endpoint is transparent rule-based decision support and does not claim model accuracy. For CNN training:

```powershell
pip install -r requirements-ai.txt
python ai/train_skin_model.py --data-dir C:\path\to\dataset --epochs 25
```

The dataset must contain `train`, `validation`, and `test` directories with one condition directory per class. The script prints the measured test metrics and saves the checkpoint; it does not fabricate results.

## Nearby veterinary clinics

The `/nearby-clinics` page searches live OpenStreetMap data:

- Overpass is attempted first.
- Nominatim is used as a labelled fallback when Overpass is unavailable.
- Nagpur is the default location if geolocation permission is denied.
- No clinic name, address, phone, rating, hours, or distance is fabricated.
- Ratings remain unavailable unless a reliable source supplies them.
- OSM records are source-verified, but not independently verified; users are told to call before visiting.

Optional provider values in `backend/.env`:

```text
OVERPASS_URL=https://overpass-api.de/api/interpreter
NOMINATIM_URL=https://nominatim.openstreetmap.org
OUTBOUND_API_TIMEOUT=15
```

## Validation

```powershell
cd backend
pytest
cd ..\frontend
npm run test
npm run build
```

## Local production-style deployment on Windows

The Windows-compatible deployment uses Waitress instead of Flask's development server and serves the built React application from the same origin.

From a PowerShell terminal:

```powershell
.\start-production.ps1
```

The script:

1. Installs frontend dependencies and builds `frontend/dist`.
2. Installs backend dependencies.
3. Creates `backend/.env` with random secrets if it does not already exist.
4. Starts Waitress on `http://localhost:5000`.

Open `http://localhost:5000`. The API is available under `/api`.

For MySQL, edit `backend/.env` and set:

```text
DATABASE_URL=mysql+pymysql://vet_user:password@localhost:3306/veterinary_healthcare
```

Run the MySQL schema from `database/schema.sql` before starting. The local setup uses SQLite by default.

To configure MySQL and the dedicated application account automatically, use the
administrator credentials only in the current PowerShell process:

```powershell
cd backend
$env:MYSQL_ROOT_PASSWORD="your-root-password"
$env:MYSQL_APP_PASSWORD="your-vet-user-password"
python configure_mysql.py
```

The script creates `veterinary_healthcare`, creates or resets `vet_user`,
grants application privileges, applies `database/schema.sql`, and updates
`backend/.env`. It does not print credentials.

## Safety

All AI outputs are preliminary decision support. The platform must not be used as a substitute for a licensed veterinarian. The image endpoint requires a trained checkpoint before disease classification is enabled; the supplied baseline explicitly reports this limitation.
