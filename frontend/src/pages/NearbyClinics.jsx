import { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  Clock,
  ExternalLink,
  List,
  LocateFixed,
  Map as MapIcon,
  MapPin,
  Navigation,
  Phone,
  Search,
  ShieldCheck,
  Star,
  Stethoscope,
} from "lucide-react";
import { api } from "../services/api";
import ClinicMap from "../components/ClinicMap";

const NAGPUR = { lat: 21.1458, lon: 79.0882 };
const LOCALITIES = [
  "Pratap Nagar", "Dharampeth", "Sadar", "Civil Lines", "Manish Nagar",
  "Wardha Road", "Nandanvan", "Trimurti Nagar", "Mankapur", "Seminary Hills",
];
const DISCOVERY_REFERENCES = [
  "Veterinary Clinical Complex",
  "Precise Pet Clinic",
  "Royal Pet Clinic",
  "Nagpur Government Veterinary Hospital",
  "Friends Pet Clinic",
  "Tail Tales Animal Healthcare",
  "LifeLine Pet Clinic",
];

function buildSearchUrl({ lat, lon, query }) {
  const params = new URLSearchParams();
  if (lat != null) params.set("lat", lat);
  if (lon != null) params.set("lon", lon);
  if (query) params.set("query", query);
  params.set("radius", "15000");
  return `/clinics/search?${params.toString()}`;
}

export default function NearbyClinics() {
  const [clinics, setClinics] = useState([]);
  const [location, setLocation] = useState({ ...NAGPUR, source: "nagpur-default" });
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [locating, setLocating] = useState(false);
  const [error, setError] = useState("");
  const [warning, setWarning] = useState("");
  const [viewMode, setViewMode] = useState("list");
  const [selectedClinic, setSelectedClinic] = useState(null);
  const [locationMessage, setLocationMessage] = useState(
    "Nagpur is the default search location."
  );

  async function fetchClinics(options = {}) {
    setLoading(true);
    setError("");
    try {
      const data = await api(buildSearchUrl({
        lat: options.lat ?? location.lat,
        lon: options.lon ?? location.lon,
        query: options.query ?? query,
      }));
      setClinics(data.clinics || []);
      setWarning(data.warning || "");
      if (data.location) {
        setLocation({
          lat: data.location.lat,
          lon: data.location.lon,
          source: data.location.source,
        });
      }
      setSelectedClinic(null);
    } catch (err) {
      setClinics([]);
      setError(err.message || "Live clinic search failed.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchClinics({ lat: NAGPUR.lat, lon: NAGPUR.lon, query: "" });
  }, []);

  function locateMe() {
    if (!navigator.geolocation) {
      setLocationMessage("Location is not supported. Nagpur remains the default.");
      return;
    }
    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const next = {
          lat: position.coords.latitude,
          lon: position.coords.longitude,
          source: "user",
        };
        setLocation(next);
        setLocationMessage("Using your current location.");
        fetchClinics({ lat: next.lat, lon: next.lon, query: "" });
        setLocating(false);
      },
      () => {
        setLocation({ ...NAGPUR, source: "nagpur-default" });
        setLocationMessage("Location permission was denied. Nagpur is being used.");
        fetchClinics({ lat: NAGPUR.lat, lon: NAGPUR.lon, query: "" });
        setLocating(false);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 300000 }
    );
  }

  function submitSearch(event) {
    event.preventDefault();
    fetchClinics({ query: query.trim() });
  }

  function searchTerm(term) {
    setQuery(term);
    fetchClinics({ query: term });
  }

  const sortedClinics = useMemo(
    () => [...clinics].sort((a, b) => a.distance_km - b.distance_km),
    [clinics]
  );

  return (
    <>
      <header className="nearby-hero">
        <div className="nearby-hero-copy">
          <span className="eyebrow">NAGPUR VETERINARY NETWORK</span>
          <h1>Find veterinary care near you</h1>
          <p>
            Search live OpenStreetMap data for veterinary hospitals, clinics,
            and pet-care centers across Nagpur.
          </p>
          <div className="location-status">
            <MapPin size={18} aria-hidden="true" />
            <span>{locationMessage}</span>
          </div>
          <button className="primary location-button" onClick={locateMe} disabled={locating}>
            <LocateFixed size={18} aria-hidden="true" />
            {locating ? "Detecting location…" : "Use my current location"}
          </button>
        </div>
        <img
          src="https://images.unsplash.com/photo-1558788353-f76d92427f16?auto=format&fit=crop&w=1200&q=82"
          alt="A healthy dog being cared for outdoors"
          loading="eager"
          fetchPriority="high"
        />
      </header>

      <section className="clinic-search-panel">
        <form onSubmit={submitSearch}>
          <Search size={20} aria-hidden="true" />
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search locality, area, or clinic name"
            aria-label="Search veterinary clinics"
          />
          <button className="primary">Search</button>
        </form>
        <div className="locality-chips" aria-label="Nagpur localities">
          {LOCALITIES.map((locality) => (
            <button key={locality} onClick={() => searchTerm(locality)}>
              {locality}
            </button>
          ))}
        </div>
      </section>

      {warning && (
        <div className="alert warning" role="status">
          <AlertTriangle size={18} aria-hidden="true" />
          {warning}
        </div>
      )}
      {error && (
        <div className="alert error" role="alert">
          <AlertTriangle size={18} aria-hidden="true" />
          {error}
        </div>
      )}

      <section className="clinic-toolbar">
        <div>
          <span className="eyebrow">LIVE RESULTS</span>
          <h2>{loading ? "Searching Nagpur…" : `${sortedClinics.length} clinics found`}</h2>
          <p>Sorted by nearest distance from your selected location.</p>
        </div>
        <div className="view-switch" role="group" aria-label="Result view">
          <button className={viewMode === "list" ? "active" : ""} onClick={() => setViewMode("list")}>
            <List size={18} aria-hidden="true" /> List
          </button>
          <button className={viewMode === "map" ? "active" : ""} onClick={() => setViewMode("map")}>
            <MapIcon size={18} aria-hidden="true" /> Map
          </button>
        </div>
      </section>

      {viewMode === "map" && (
        <section className="clinic-map-panel">
          <ClinicMap
            clinics={sortedClinics}
            location={location}
            selectedClinic={selectedClinic}
            onSelect={setSelectedClinic}
          />
        </section>
      )}

      {viewMode === "list" && (
        <section className="clinic-grid">
          {sortedClinics.map((clinic) => (
            <article className="clinic-card" key={clinic.id}>
              <div className="clinic-card-top">
                <div className="clinic-icon"><Stethoscope size={24} aria-hidden="true" /></div>
                <span className={`verification ${clinic.details_status}`}>
                  <ShieldCheck size={15} aria-hidden="true" />
                  {clinic.details_status === "complete" ? "Source-verified" : "Partial source data"}
                </span>
              </div>
              <h3>{clinic.name}</h3>
              <p className="clinic-address">
                <MapPin size={17} aria-hidden="true" />
                {clinic.address || "Address unavailable from live source"}
              </p>
              <div className="clinic-facts">
                <span><Navigation size={16} aria-hidden="true" /> {clinic.distance_km} km away</span>
                <span><Star size={16} aria-hidden="true" /> Rating unavailable</span>
                <span><Clock size={16} aria-hidden="true" /> {clinic.opening_hours || "Hours unavailable"}</span>
              </div>
              <div className="clinic-services">
                {clinic.services.length ? clinic.services.slice(0, 4).map((service) => (
                  <span key={service}>{service}</span>
                )) : <span>Service details unavailable</span>}
              </div>
              <p className="source-note">{clinic.source_warning}</p>
              <div className="clinic-actions">
                {clinic.phone ? (
                  <a className="primary" href={`tel:${clinic.phone.replace(/[^\d+]/g, "")}`}>
                    <Phone size={17} aria-hidden="true" /> Call
                  </a>
                ) : (
                  <button className="secondary" disabled>Phone unavailable</button>
                )}
                <a className="secondary" href={clinic.directions_url} target="_blank" rel="noreferrer">
                  <Navigation size={17} aria-hidden="true" /> Directions
                </a>
                <a className="source-link" href={clinic.source_url} target="_blank" rel="noreferrer">
                  OSM record <ExternalLink size={14} aria-hidden="true" />
                </a>
              </div>
            </article>
          ))}
        </section>
      )}

      {!loading && !error && sortedClinics.length === 0 && (
        <section className="panel empty-state">
          <MapPin size={34} aria-hidden="true" />
          <h2>No live clinics found for this search</h2>
          <p>Try a Nagpur locality or one of the discovery reference searches below.</p>
        </section>
      )}

      <section className="reference-panel">
        <div>
          <span className="eyebrow">DISCOVERY REFERENCES</span>
          <h2>Verify known Nagpur clinic names</h2>
          <p>
            These are search references only. A clinic appears only when a live
            OpenStreetMap source returns its name and coordinates.
          </p>
        </div>
        <div className="reference-list">
          {DISCOVERY_REFERENCES.map((reference) => (
            <button key={reference} onClick={() => searchTerm(reference)}>
              {reference}
            </button>
          ))}
        </div>
      </section>
    </>
  );
}
