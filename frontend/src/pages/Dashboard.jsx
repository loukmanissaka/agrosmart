import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from "leaflet";
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

// Fix Leaflet icons
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
});

// ==================== COMPOSANT CARTE ====================
function Map({ pois }) {
  return (
    <div style={{ height: '400px', width: '100%', borderRadius: '8px', overflow: 'hidden' }}>
      <MapContainer
        center={[14.7167, -17.4677]} 
        zoom={8}
        style={{ height: '100%', width: '100%' }}
      >
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution='&copy; OpenStreetMap contributors'
        />
        {pois.map(poi => (
          <Marker key={poi.id} position={[poi.latitude, poi.longitude]}>
            <Popup>
              <strong>{poi.name}</strong><br />
              {poi.type} - {poi.region}
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}

// ==================== STAT CARD ====================
function StatCard({ title, value, unit, icon, trend, color }) {
  return (
    <div style={{
      background: 'white',
      padding: '20px',
      borderRadius: '12px',
      boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
      border: `3px solid ${color || '#22c55e'}`
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <p style={{ fontSize: '14px', color: '#666', margin: '0 0 8px 0' }}>{title}</p>
          <h2 style={{ fontSize: '32px', margin: '0', color: '#1a1a1a' }}>
            {value} <span style={{ fontSize: '16px', color: '#666' }}>{unit}</span>
          </h2>
          {trend !== undefined && (
            <p style={{ 
              fontSize: '12px', 
              margin: '8px 0 0 0',
              color: trend > 0 ? '#22c55e' : '#ef4444'
            }}>
              {trend > 0 ? '↑' : '↓'} {Math.abs(trend)}% vs mois dernier
            </p>
          )}
        </div>
        <div style={{ fontSize: '40px' }}>{icon}</div>
      </div>
    </div>
  );
}

// ==================== FETCH METEO ====================
const fetchWeather = async (lat = 14.7167, lon = -17.4677) => {
  try {
    const apiKey =
      import.meta.env.VITE_OPENWEATHER_API_KEY ||
      process.env.REACT_APP_OPENWEATHER_API_KEY;

    const url = `https://api.openweathermap.org/data/2.5/weather?lat=${lat}&lon=${lon}&units=metric&lang=fr&appid=${apiKey}`;

    const response = await fetch(url);
    if (!response.ok) throw new Error("Erreur API météo");

    const data = await response.json();

    return {
      temperature: Math.round(data.main.temp),
      humidity: data.main.humidity,
      rainfall: data.rain?.["1h"] || 0,
      description: data.weather[0].description,
      icon: data.weather[0].icon
    };
  } catch (error) {
    console.error("Erreur météo:", error);
    return null;
  }
};

// ==================== DASHBOARD ====================
export default function Dashboard() {
  const [stats, setStats] = useState({
    total_pois: 0,
    by_type: {},
    total_production_tonnes: 0
  });
  const [pois, setPois] = useState([]);
  const [loading, setLoading] = useState(true);
  const [weatherData, setWeatherData] = useState(null);

  useEffect(() => {
    // Charger stats
    fetch('/api/pois/stats')
      .then(res => res.json())
      .then(data => {
        setStats(data);
        setLoading(false);
      })
      .catch(err => {
        console.error('Erreur chargement stats:', err);
        setLoading(false);
      });

    // Charger POIs
    fetch('/api/pois?limit=100')
      .then(res => res.json())
      .then(data => setPois(data))
      .catch(err => console.error('Erreur chargement POIs:', err));

    // Charger météo dynamique
    fetchWeather().then(data => {
      if (data) setWeatherData(data);
    });

    // Rafraîchissement toutes les 60 secondes
    const interval = setInterval(() => {
      fetchWeather().then(data => {
        if (data) setWeatherData(data);
      });
    }, 60000);

    return () => clearInterval(interval);

  }, []);

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{ fontSize: '48px', marginBottom: '16px' }}>⏳</div>
          <p>Chargement du dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div style={{ minHeight: '100vh', background: '#f5f5f5' }}>
      
      {/* HEADER */}
      <header style={{
        background: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
        color: 'white',
        padding: '24px 32px',
        boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
      }}>
        <div style={{ maxWidth: '1400px', margin: '0 auto' }}>
          <h1 style={{ margin: '0 0 8px 0', fontSize: '32px', fontWeight: 'bold' }}>
            🌍 AgriSmart Africa Dashboard
          </h1>
          <p style={{ margin: 0, opacity: 0.9 }}>
            Plateforme de gestion intelligente des exploitations agricoles
          </p>
        </div>
      </header>

      {/* MAIN CONTENT */}
      <main style={{ maxWidth: '1400px', margin: '0 auto', padding: '32px' }}>
        
        {/* STATISTIQUES PRINCIPALES */}
        <section style={{ marginBottom: '32px' }}>
          <h2 style={{ fontSize: '24px', marginBottom: '16px' }}>📊 Vue d'ensemble</h2>
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
            gap: '20px'
          }}>

            <StatCard
              title="Total Exploitations"
              value={stats.total_pois}
              icon="🏢"
              trend={12}
              color="#22c55e"
            />

            <StatCard
              title="Production Totale"
              value={stats.total_production_tonnes?.toFixed(1) || 0}
              unit="tonnes"
              icon="🌾"
              trend={8}
              color="#3b82f6"
            />

            <StatCard
              title="Température"
              value={weatherData?.temperature || '--'}
              unit="°C"
              icon={
                weatherData?.icon ? (
                  <img
                    src={`https://openweathermap.org/img/wn/${weatherData.icon}.png`}
                    alt=""
                    style={{ width: 40, height: 40 }}
                  />
                ) : "🌡️"
              }
              color="#f59e0b"
            />

            <StatCard
              title="Humidité"
              value={weatherData?.humidity || '--'}
              unit="%"
              icon="💧"
              color="#06b6d4"
            />

          </div>
        </section>

        {/* MAP */}
        <section style={{ marginBottom: '32px' }}>
          <h2 style={{ fontSize: '24px', marginBottom: '16px' }}>🗺️ Carte des Exploitations</h2>
          <div style={{
            background: 'white',
            padding: '20px',
            borderRadius: '12px',
            boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
          }}>
            <Map pois={pois} />
          </div>
        </section>

        {/* REPARTITION PAR TYPE */}
        <section style={{ marginBottom: '32px' }}>
          <h2 style={{ fontSize: '24px', marginBottom: '16px' }}>📈 Répartition par Type</h2>
          <div style={{
            background: 'white',
            padding: '24px',
            borderRadius: '12px',
            boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
          }}>
            <div style={{ 
              display: 'grid', 
              gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', 
              gap: '16px' 
            }}>
              {Object.entries(stats.by_type || {}).map(([type, count]) => (
                <div key={type} style={{
                  padding: '16px',
                  background: '#f9fafb',
                  borderRadius: '8px',
                  borderLeft: '4px solid #22c55e'
                }}>
                  <p style={{ fontSize: '14px', color: '#666', margin: '0 0 4px 0' }}>{type}</p>
                  <p style={{ fontSize: '24px', fontWeight: 'bold', margin: 0 }}>{count}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* ALERTES */}
        <section>
          <h2 style={{ fontSize: '24px', marginBottom: '16px' }}>🔔 Alertes Récentes</h2>
          <div style={{
            background: 'white',
            padding: '24px',
            borderRadius: '12px',
            boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
          }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <Alert
                type="info"
                message="Prévision de pluie dans 2 jours - Planifier l'irrigation en conséquence"
                time="Il y a 2 heures"
              />
              <Alert
                type="warning"
                message="NDVI en baisse sur la parcelle #245 - Vérification recommandée"
                time="Il y a 5 heures"
              />
              <Alert
                type="success"
                message="Récolte terminée sur 3 parcelles - Rendement : +15% vs prévisions"
                time="Hier"
              />
            </div>
          </div>
        </section>

      </main>
    </div>
  );
}

// ==================== ALERT BOX ====================
function Alert({ type, message, time }) {
  const colors = {
    info: { bg: '#dbeafe', border: '#3b82f6', icon: 'ℹ️' },
    warning: { bg: '#fef3c7', border: '#f59e0b', icon: '⚠️' },
    success: { bg: '#dcfce7', border: '#22c55e', icon: '✅' }
  };

  const style = colors[type] || colors.info;

  return (
    <div style={{
      padding: '16px',
      background: style.bg,
      borderLeft: `4px solid ${style.border}`,
      borderRadius: '8px'
    }}>
      <div style={{ display: 'flex', gap: '12px' }}>
        <span style={{ fontSize: '20px' }}>{style.icon}</span>
        <div>
          <p style={{ margin: 0, fontWeight: '500' }}>{message}</p>
          <p style={{ margin: '4px 0 0 0', fontSize: '12px', color: '#666' }}>{time}</p>
        </div>
      </div>
    </div>
  );
}
