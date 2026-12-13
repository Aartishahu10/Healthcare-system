from io import BytesIO
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import get_jwt_identity
from ..extensions import db
from ..models import User, Pet, MedicalRecord, Prescription, Vaccination
from ..utils.auth import roles_required

medical_bp = Blueprint("medical", __name__)


@medical_bp.get("/pets/<int:pet_id>/records")
@roles_required("owner", "doctor", "admin")
def records(pet_id):
    pet = db.session.get(Pet, pet_id)
    if not pet:
        return jsonify({"error": "Pet not found"}), 404
    user = db.session.get(User, int(get_jwt_identity()))
    if user.role == "owner" and pet.owner_id != user.owner.id:
        return jsonify({"error": "Access denied"}), 403
    return jsonify([{
        "id": r.id, "diagnosis": r.diagnosis, "symptoms": r.symptoms,
        "clinical_notes": r.clinical_notes, "created_at": r.created_at.isoformat(),
        "prescriptions": [{"id": p.id, "medication": p.medication, "dosage": p.dosage,
                           "duration": p.duration, "instructions": p.instructions}
                          for p in r.prescriptions]
    } for r in pet.records])


@medical_bp.post("/medical-records")
@roles_required("doctor")
def create_record():
    data = request.get_json(silent=True) or {}
    if not data.get("pet_id"):
        return jsonify({"error": "pet_id is required"}), 400
    user = db.session.get(User, int(get_jwt_identity()))
    record = MedicalRecord(pet_id=data["pet_id"], doctor_id=user.doctor.id,
                           diagnosis=data.get("diagnosis"), symptoms=data.get("symptoms"),
                           clinical_notes=data.get("clinical_notes"),
                           appointment_id=data.get("appointment_id"))
    db.session.add(record)
    db.session.flush()
    for rx in data.get("prescriptions", []):
        db.session.add(Prescription(record_id=record.id, medication=rx["medication"],
                                    dosage=rx["dosage"], duration=rx.get("duration"),
                                    instructions=rx.get("instructions")))
    db.session.commit()
    return jsonify({"id": record.id}), 201


@medical_bp.post("/vaccinations")
@roles_required("doctor")
def add_vaccination():
    data = request.get_json(silent=True) or {}
    required = ("pet_id", "vaccine_name", "administered_at")
    if not all(data.get(k) for k in required):
        return jsonify({"error": "pet_id, vaccine_name and administered_at are required"}), 400
    from datetime import date
    try:
        administered = date.fromisoformat(data["administered_at"])
        due = date.fromisoformat(data["next_due_at"]) if data.get("next_due_at") else None
    except ValueError:
        return jsonify({"error": "Dates must use YYYY-MM-DD"}), 400
    item = Vaccination(pet_id=data["pet_id"], vaccine_name=data["vaccine_name"],
                       administered_at=administered, next_due_at=due,
                       batch_number=data.get("batch_number"))
    db.session.add(item)
    db.session.commit()
    return jsonify({"id": item.id}), 201


def _simple_pdf(lines):
    escaped = [line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") for line in lines]
    commands = ["BT", "/F1 12 Tf", "72 750 Td"]
    for index, line in enumerate(escaped):
        if index:
            commands.append("0 -24 Td")
        commands.append(f"({line}) Tj")
    commands.append("ET")
    stream = "\n".join(commands).encode("latin-1", "replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n".encode())
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")
    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode())
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref}\n%%EOF\n".encode()
    )
    return bytes(pdf)


@medical_bp.get("/pets/<int:pet_id>/report.pdf")
@roles_required("owner", "doctor", "admin")
def pet_report(pet_id):
    pet = db.session.get(Pet, pet_id)
    if not pet:
        return jsonify({"error": "Pet not found"}), 404
    user = db.session.get(User, int(get_jwt_identity()))
    if user.role == "owner" and pet.owner_id != user.owner.id:
        return jsonify({"error": "Access denied"}), 403
    lines = [
        "Smart Veterinary Healthcare - Medical Report",
        f"Pet: {pet.name} ({pet.species})",
        f"Breed: {pet.breed or 'Not recorded'}",
        "Medical records",
    ]
    lines.extend(
        f"{record.created_at.date().isoformat()} - {record.diagnosis or 'No diagnosis'}"
        for record in pet.records
    )
    lines.append("Preliminary platform report - verify findings with a licensed veterinarian.")
    output = BytesIO(_simple_pdf(lines))
    output.seek(0)
    return send_file(output, mimetype="application/pdf", as_attachment=True,
                     download_name=f"{pet.name.lower().replace(' ', '-')}-medical-report.pdf")

