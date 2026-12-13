import { useEffect } from "react";
import L from "leaflet";
import { Circle, MapContainer, Marker, Popup, TileLayer, useMap } from "react-leaflet";
import "leaflet/dist/leaflet.css";

const clinicIcon = L.divIcon({
  className: "clinic-marker",
  html: '<span class="clinic-marker-dot"><b>+</b></span>',
  iconSize: [34, 34],
  iconAnchor: [17, 34],
  popupAnchor: [0, -34],
});

const userIcon = L.divIcon({
  className: "user-marker",
  html: '<span class="user-marker-dot"></span>',
  iconSize: [24, 24],
  iconAnchor: [12, 12],
});

function MapUpdater({ center, zoom }) {
  const map = useMap();
  useEffect(() => {
    map.flyTo(center, zoom, { duration: 0.8 });
    map.invalidateSize();
  }, [center, zoom, map]);
  return null;
}

export default function ClinicMap({ clinics, location, selectedClinic, onSelect }) {
  const center = selectedClinic
    ? [selectedClinic.lat, selectedClinic.lon]
    : [location.lat, location.lon];
  return (
    <MapContainer
      center={center}
      zoom={13}
      scrollWheelZoom
      className="clinic-map"
      aria-label="Interactive map of veterinary clinics"
    >
      <TileLayer
        attribution="&copy; OpenStreetMap contributors"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <MapUpdater center={center} zoom={selectedClinic ? 15 : 13} />
      {location.source === "user" && (
        <>
          <Circle center={center} radius={80} pathOptions={{ color: "#1789fc", fillOpacity: 0.15 }} />
          <Marker position={center} icon={userIcon}>
            <Popup>Your current location</Popup>
          </Marker>
        </>
      )}
      {clinics.map((clinic) => (
        <Marker
          key={clinic.id}
          position={[clinic.lat, clinic.lon]}
          icon={clinicIcon}
          eventHandlers={{ click: () => onSelect(clinic) }}
        >
          <Popup>
            <strong>{clinic.name}</strong>
            <br />
            {clinic.address || "Address unavailable"}
            <br />
            {clinic.distance_km} km away
          </Popup>
        </Marker>
      ))}
    </MapContainer>
  );
}
