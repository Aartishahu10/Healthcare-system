# Architecture

```mermaid
flowchart LR
  UI[React SPA] -->|HTTPS + JWT| API[Flask REST API]
  API --> AUTH[JWT / RBAC]
  API --> SERVICES[Pet / Appointment / Medical Services]
  API --> AI[Symptom / Image / Chat Services]
  SERVICES --> ORM[SQLAlchemy]
  ORM --> DB[(MySQL)]
  AI --> CNN[Optional TensorFlow CNN]
  AI --> XAI[Grad-CAM]
```

## Trust boundaries

- Browser tokens are stored in local storage and sent as bearer tokens.
- Every protected endpoint verifies JWT claims and role.
- Owner resources are filtered by owner identity; doctors receive assigned workflow data.
- Passwords use Werkzeug PBKDF2 hashing.
- Uploaded images are checked for MIME type and decoded before processing.
- Secrets and database credentials come from environment variables.

## Database relationships

`users` has one `pet_owners` or `doctors` profile. Owners have pets. Pets have appointments, medical records, and vaccinations. Medical records own prescriptions. AI predictions and chat history reference users. Foreign keys enforce referential integrity and cascade only where ownership is explicit.

## Deployment notes

Use a managed MySQL database, HTTPS termination, a strong random `SECRET_KEY` and `JWT_SECRET_KEY`, restricted CORS origins, database backups, and a separate upload/storage service. Replace the development SQLite fallback in production.
