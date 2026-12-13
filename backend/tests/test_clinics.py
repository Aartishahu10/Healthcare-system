from app.routes.clinics import haversine, parse_nominatim_result


def test_haversine_distance():
    distance = haversine(21.1458, 79.0882, 21.1458, 79.0882)
    assert distance == 0


def test_nominatim_result_preserves_live_fields():
    result = parse_nominatim_result({
        "name": "Rudra Pet Veterinary Clinic",
        "lat": "21.1050749",
        "lon": "79.0520712",
        "display_name": "Rudra Pet Veterinary Clinic, Nagpur",
        "osm_type": "node",
        "osm_id": 12484476018,
        "category": "amenity",
        "type": "veterinary",
        "extratags": {"phone": "083293 36240"},
    }, 21.1458, 79.0882)

    assert result["name"] == "Rudra Pet Veterinary Clinic"
    assert result["phone"] == "083293 36240"
    assert result["source"] == "nominatim"
    assert result["verification_status"] == "source-verified"
    assert result["rating"] is None
