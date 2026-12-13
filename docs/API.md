# REST API

All protected requests require `Authorization: Bearer <token>`.

| Method | Endpoint | Role | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Register owner or doctor |
| POST | `/api/auth/login` | Public | Obtain JWT |
| GET | `/api/auth/me` | Authenticated | Current user |
| GET/POST | `/api/pets` | Owner/Admin | List/create pets |
| PUT/PATCH | `/api/pets/{id}` | Owner | Update owned pet |
| GET/POST | `/api/appointments` | Owner/Doctor/Admin | List/create appointments |
| PATCH | `/api/appointments/{id}/status` | Doctor/Admin | Update status |
| GET | `/api/pets/{id}/records` | Owner/Doctor/Admin | Medical history |
| POST | `/api/medical-records` | Doctor | Create record/prescriptions |
| POST | `/api/vaccinations` | Doctor | Record vaccination |
| GET | `/api/pets/{id}/report.pdf` | Owner/Doctor/Admin | Download PDF |
| POST | `/api/ai/symptoms` | Owner/Doctor | Supported symptom assessment |
| POST | `/api/ai/skin` | Owner | Multipart image assessment |
| POST | `/api/ai/chat` | Owner/Doctor | General-care chat response |
| GET | `/api/notifications` | Authenticated | Notification list |
| GET | `/api/admin/analytics` | Admin | Platform counts/status chart |
| GET | `/api/admin/users` | Admin | User list |
| GET | `/api/clinics/search` | Owner/Doctor/Admin | Live Nagpur veterinary clinic search |

## Clinic search

`GET /api/clinics/search?lat=21.1458&lon=79.0882&query=Dharampeth&radius=15000`

- `lat` and `lon` are optional; Nagpur defaults are used when omitted.
- `query` supports a locality, area, or clinic-name search.
- `radius` is clamped to 1–50 km.
- The API attempts Overpass first and falls back to live Nominatim/OpenStreetMap data.
- Returned records contain only fields supplied by the live source.
- `rating` is `null` when no reliable rating source is available.
- `verification_status` identifies a live OSM source record, not independent clinical verification.
- Call the clinic before visiting; details may be incomplete or stale.

## Error format

Errors return JSON:

```json
{"error": "Human-readable reason"}
```

Common status codes: `400` invalid input, `401` invalid credentials, `403` insufficient role, `404` missing resource, `409` duplicate, `413` oversized upload.
