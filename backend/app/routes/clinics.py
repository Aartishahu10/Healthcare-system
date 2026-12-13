import json
import math
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from flask import Blueprint, current_app, jsonify, request

from ..utils.auth import roles_required

clinics_bp = Blueprint("clinics", __name__)

NAGPUR = {"lat": 21.1458, "lon": 79.0882}
NAGPUR_VIEWBOX = "78.75,21.25,79.30,21.05"


def haversine(lat1, lon1, lat2, lon2):
    radius = 6371.0
    lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    value = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return radius * 2 * math.asin(math.sqrt(value))


def outbound_json(url, params):
    query = urlencode(params)
    separator = "&" if "?" in url else "?"
    request_object = Request(
        f"{url}{separator}{query}",
        headers={
            "User-Agent": "Healthcare-System-Nagpur/1.0 (local veterinary care application)",
            "Accept": "application/json",
        },
    )
    timeout = current_app.config["OUTBOUND_API_TIMEOUT"]
    try:
        with urlopen(request_object, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError("Live map provider unavailable") from exc


def geocode(query):
    params = {
        "q": f"{query} Nagpur Maharashtra India",
        "format": "jsonv2",
        "addressdetails": 1,
        "limit": 1,
        "bounded": 1,
        "viewbox": NAGPUR_VIEWBOX,
    }
    results = outbound_json(
        f"{current_app.config['NOMINATIM_URL'].rstrip('/')}/search", params
    )
    if not results:
        return None
    return float(results[0]["lat"]), float(results[0]["lon"])


def overpass_search(lat, lon, radius):
    query = (
        "[out:json][timeout:15];"
        f"(nwr[\"amenity\"=\"veterinary\"](around:{radius},{lat},{lon});"
        f"nwr[\"healthcare\"=\"veterinary\"](around:{radius},{lat},{lon});"
        f"nwr[\"shop\"=\"pet\"](around:{radius},{lat},{lon});"
        ");out center tags;"
    )
    return outbound_json(
        current_app.config["OVERPASS_URL"], {"data": query}
    )


def nominatim_search(query):
    params = {
        "q": f"{query} Nagpur Maharashtra India",
        "format": "jsonv2",
        "addressdetails": 1,
        "extratags": 1,
        "namedetails": 1,
        "limit": 30,
        "bounded": 1,
        "viewbox": NAGPUR_VIEWBOX,
    }
    return outbound_json(
        f"{current_app.config['NOMINATIM_URL'].rstrip('/')}/search", params
    )


def address_from_tags(tags):
    parts = []
    for key in (
        "addr:housenumber", "addr:street", "addr:suburb", "addr:neighbourhood",
        "addr:locality",
        "addr:district", "addr:city", "addr:postcode",
    ):
        if tags.get(key):
            parts.append(tags[key])
    return ", ".join(parts) or None


def services_from_tags(tags):
    services = []
    for key, value in tags.items():
        if key in {"healthcare:speciality", "service:vet"} or key.startswith("service:"):
            if value and value not in services:
                services.extend(part.strip() for part in value.split(";") if part.strip())
    if tags.get("healthcare"):
        services.append(tags["healthcare"])
    if tags.get("amenity"):
        services.append(tags["amenity"])
    return list(dict.fromkeys(services))


def parse_overpass_element(element, origin_lat, origin_lon):
    tags = element.get("tags", {})
    lat = element.get("lat") or element.get("center", {}).get("lat")
    lon = element.get("lon") or element.get("center", {}).get("lon")
    name = tags.get("name")
    if not name or lat is None or lon is None:
        return None
    lat, lon = float(lat), float(lon)
    address = address_from_tags(tags)
    phone = tags.get("phone") or tags.get("contact:phone")
    hours = tags.get("opening_hours")
    source_id = f"{element.get('type')}/{element.get('id')}"
    return {
        "id": source_id,
        "name": name,
        "address": address,
        "phone": phone,
        "opening_hours": hours,
        "services": services_from_tags(tags),
        "rating": None,
        "rating_count": None,
        "lat": lat,
        "lon": lon,
        "distance_km": round(haversine(origin_lat, origin_lon, lat, lon), 2),
        "source": "overpass",
        "source_id": source_id,
        "source_url": f"https://www.openstreetmap.org/{element.get('type')}/{element.get('id')}",
        "verification_status": "source-verified",
        "details_status": "complete" if address and phone and hours else "partial",
        "source_warning": "Live OpenStreetMap record. Call the clinic to verify current details.",
        "directions_url": (
            f"https://www.google.com/maps/dir/?api=1&destination={lat},{lon}"
        ),
    }


def parse_nominatim_result(item, origin_lat, origin_lon):
    name = item.get("name") or item.get("namedetails", {}).get("name")
    lat, lon = item.get("lat"), item.get("lon")
    if not name or lat is None or lon is None:
        return None
    lat, lon = float(lat), float(lon)
    extra = item.get("extratags", {}) or {}
    address = item.get("display_name")
    phone = extra.get("phone") or extra.get("contact:phone")
    hours = extra.get("opening_hours")
    services = services_from_tags(extra)
    if item.get("category") or item.get("type"):
        services.append(item.get("category") or item.get("type"))
    osm_type = item.get("osm_type")
    osm_id = item.get("osm_id")
    source_id = f"{osm_type}/{osm_id}"
    return {
        "id": source_id,
        "name": name,
        "address": address,
        "phone": phone,
        "opening_hours": hours,
        "services": list(dict.fromkeys(services)),
        "rating": None,
        "rating_count": None,
        "lat": lat,
        "lon": lon,
        "distance_km": round(haversine(origin_lat, origin_lon, lat, lon), 2),
        "source": "nominatim",
        "source_id": source_id,
        "source_url": f"https://www.openstreetmap.org/{osm_type}/{osm_id}",
        "verification_status": "source-verified",
        "details_status": "complete" if address and phone and hours else "partial",
        "source_warning": "Live OpenStreetMap/Nominatim record. Call the clinic to verify current details.",
        "directions_url": (
            f"https://www.google.com/maps/dir/?api=1&destination={lat},{lon}"
        ),
    }


@clinics_bp.get("/clinics/search")
@roles_required("owner", "doctor", "admin")
def search_clinics():
    query = (request.args.get("query") or "").strip()
    try:
        lat = float(request.args.get("lat", NAGPUR["lat"]))
        lon = float(request.args.get("lon", NAGPUR["lon"]))
        radius = int(request.args.get("radius", "15000"))
    except ValueError:
        return jsonify({"error": "Latitude, longitude and radius must be numbers"}), 400
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return jsonify({"error": "Latitude or longitude is outside the valid range"}), 400
    radius = min(max(radius, 1000), 50000)
    location_source = "user" if request.args.get("lat") and request.args.get("lon") else "nagpur-default"

    if query:
        try:
            geocoded = geocode(query)
            if geocoded:
                lat, lon = geocoded
                location_source = "query"
        except RuntimeError:
            pass

    try:
        overpass = overpass_search(lat, lon, radius)
        clinics = [
            parsed
            for element in overpass.get("elements", [])
            if (parsed := parse_overpass_element(element, lat, lon)) is not None
        ]
        source = "overpass"
        warning = None
    except RuntimeError:
        try:
            fallback_query = query or "pet clinic"
            nominatim = nominatim_search(fallback_query)
            clinics = [
                parsed
                for item in nominatim
                if (parsed := parse_nominatim_result(item, lat, lon)) is not None
            ]
            source = "nominatim"
            warning = (
                "Overpass was unavailable. Results are live OpenStreetMap/Nominatim "
                "fallback data and may be incomplete."
            )
        except RuntimeError:
            return jsonify({
                "error": "Live map providers are unavailable. Please try again later.",
                "source": "unavailable",
            }), 502

    clinics.sort(key=lambda item: item["distance_km"])
    return jsonify({
        "clinics": clinics,
        "source": source,
        "warning": warning,
        "location": {
            "lat": lat,
            "lon": lon,
            "source": location_source,
            "city": "Nagpur",
            "state": "Maharashtra",
        },
        "disclaimer": (
            "Live map data is provided by OpenStreetMap. Listings are not "
            "independently verified; call before visiting."
        ),
    })
