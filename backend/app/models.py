from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    owner = db.relationship("PetOwner", back_populates="user", uselist=False)
    doctor = db.relationship("Doctor", back_populates="user", uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def public(self):
        return {
            "id": self.id, "email": self.email, "role": self.role,
            "full_name": self.full_name, "phone": self.phone,
            "is_active": self.is_active,
        }


class PetOwner(db.Model):
    __tablename__ = "pet_owners"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    address = db.Column(db.String(255))
    user = db.relationship("User", back_populates="owner")
    pets = db.relationship("Pet", back_populates="owner", cascade="all, delete-orphan")


class Doctor(db.Model):
    __tablename__ = "doctors"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    specialization = db.Column(db.String(120), nullable=False)
    license_number = db.Column(db.String(80), unique=True, nullable=False)
    experience_years = db.Column(db.Integer, default=0)
    consultation_fee = db.Column(db.Numeric(10, 2), default=0)
    user = db.relationship("User", back_populates="doctor")
    appointments = db.relationship("Appointment", back_populates="doctor")


class Pet(db.Model):
    __tablename__ = "pets"
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("pet_owners.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    species = db.Column(db.String(80), nullable=False)
    breed = db.Column(db.String(120))
    date_of_birth = db.Column(db.Date)
    sex = db.Column(db.String(20))
    color = db.Column(db.String(80))
    weight_kg = db.Column(db.Numeric(7, 2))
    medical_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    owner = db.relationship("PetOwner", back_populates="pets")
    appointments = db.relationship("Appointment", back_populates="pet", cascade="all, delete-orphan")
    records = db.relationship("MedicalRecord", back_populates="pet", cascade="all, delete-orphan")
    vaccinations = db.relationship("Vaccination", back_populates="pet", cascade="all, delete-orphan")

    def public(self):
        return {
            "id": self.id, "name": self.name, "species": self.species,
            "breed": self.breed, "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "sex": self.sex, "color": self.color, "weight_kg": float(self.weight_kg) if self.weight_kg else None,
            "medical_notes": self.medical_notes,
        }


class Appointment(db.Model):
    __tablename__ = "appointments"
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False, index=True)
    scheduled_at = db.Column(db.DateTime, nullable=False, index=True)
    reason = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default="requested", nullable=False, index=True)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    pet = db.relationship("Pet", back_populates="appointments")
    doctor = db.relationship("Doctor", back_populates="appointments")


class MedicalRecord(db.Model):
    __tablename__ = "medical_records"
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointments.id"))
    diagnosis = db.Column(db.Text)
    symptoms = db.Column(db.Text)
    clinical_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    pet = db.relationship("Pet", back_populates="records")
    prescriptions = db.relationship("Prescription", back_populates="record", cascade="all, delete-orphan")


class Prescription(db.Model):
    __tablename__ = "prescriptions"
    id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.Integer, db.ForeignKey("medical_records.id", ondelete="CASCADE"), nullable=False)
    medication = db.Column(db.String(255), nullable=False)
    dosage = db.Column(db.String(120), nullable=False)
    duration = db.Column(db.String(120))
    instructions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    record = db.relationship("MedicalRecord", back_populates="prescriptions")


class Vaccination(db.Model):
    __tablename__ = "vaccinations"
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    vaccine_name = db.Column(db.String(120), nullable=False)
    administered_at = db.Column(db.Date, nullable=False)
    next_due_at = db.Column(db.Date)
    batch_number = db.Column(db.String(80))
    pet = db.relationship("Pet", back_populates="vaccinations")


class AIPrediction(db.Model):
    __tablename__ = "ai_predictions"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    pet_id = db.Column(db.Integer, db.ForeignKey("pets.id"))
    prediction_type = db.Column(db.String(30), nullable=False)
    input_summary = db.Column(db.Text)
    result_json = db.Column(db.JSON, nullable=False)
    disclaimer = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class ChatHistory(db.Model):
    __tablename__ = "chat_history"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Notification(db.Model):
    __tablename__ = "notifications"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    read_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

