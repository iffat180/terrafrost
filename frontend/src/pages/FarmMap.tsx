import { useEffect, useRef } from "react";
import { MapContainer, TileLayer, Marker, useMap, useMapEvents } from "react-leaflet";
import L from "leaflet";
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

// Leaflet's default marker icon paths break with Vite's bundler unless we
// point them at the bundled asset URLs manually.
const defaultIcon = L.icon({
  iconUrl: markerIcon,
  iconRetinaUrl: markerIcon2x,
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

interface Props {
  center: [number, number];
  pin: [number, number] | null;
  onPick: (lat: number, lng: number) => void;
  existingFarms: { lat: number; lng: number; name: string }[];
  flyToPin?: number; // bump this number to trigger a fly-to (e.g. after an address search)
}

function ClickHandler({ onPick }: { onPick: (lat: number, lng: number) => void }) {
  useMapEvents({
    click(e) {
      onPick(e.latlng.lat, e.latlng.lng);
    },
  });
  return null;
}

function FlyToPin({ pin, trigger }: { pin: [number, number] | null; trigger?: number }) {
  const map = useMap();
  const lastTrigger = useRef(trigger);
  useEffect(() => {
    if (pin && trigger !== undefined && trigger !== lastTrigger.current) {
      lastTrigger.current = trigger;
      map.flyTo(pin, 14, { duration: 1 });
    }
  }, [pin, trigger, map]);
  return null;
}

export default function FarmMap({ center, pin, onPick, existingFarms, flyToPin }: Props) {
  return (
    <MapContainer center={center} zoom={11} style={{ height: 400, width: "100%", borderRadius: 8 }}>
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      />
      <ClickHandler onPick={onPick} />
      <FlyToPin pin={pin} trigger={flyToPin} />
      {existingFarms.map((f, i) => (
        <Marker key={i} position={[f.lat, f.lng]} icon={defaultIcon} />
      ))}
      {pin && <Marker position={pin} icon={defaultIcon} />}
    </MapContainer>
  );
}
