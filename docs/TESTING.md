# Testing and quality assurance

## Backend

`pytest` uses an isolated SQLite database and verifies health, registration, login, pet CRUD, and role authorization.

## Frontend

`npm run test` runs component tests in jsdom. `npm run build` verifies production compilation.

## AI evaluation

The CNN training script prints test loss and test accuracy from the actual test split. It does not provide or claim a score unless a real dataset is used. Test data must be held out and should be evaluated with confusion matrices and per-class precision/recall before clinical consideration.

## Manual acceptance workflow

1. Register an owner and create a pet.
2. Register a doctor and use the doctor ID to request an appointment.
3. Log in as doctor, confirm the appointment, and create a medical record.
4. Verify owner access to the record and PDF report.
5. Submit supported symptoms and confirm the disclaimer.
6. Verify owner cannot access admin analytics.
