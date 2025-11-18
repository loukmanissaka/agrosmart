import React, { useEffect, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet'
import { poisApi } from '../api/pois'
import { Search, Filter } from 'lucide-react'
import 'leaflet/dist/leaflet.css'

function MapView() {
  const [pois, setPois] = useState([])
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({
    type: '',
    region: '',
    search: ''
  })

  useEffect(() => {
    loadPois()
  }, [filters])

  const loadPois = async () => {
    try {
      setLoading(true)
      const data = await poisApi.getAll(filters)
      setPois(data)
    } catch (error) {
      console.error('Error loading POIs:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="h-full flex flex-col">
      <div className="bg-white border-b p-4">
        <div className="flex items-center space-x-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={18} />
            <input
              type="text"
              placeholder="Rechercher un POI..."
              value={filters.search}
              onChange={(e) => setFilters({ ...filters, search: e.target.value })}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500"
            />
          </div>
          <select
            value={filters.type}
            onChange={(e) => setFilters({ ...filters, type: e.target.value })}
            className="px-4 py-2 border border-gray-300 rounded-lg"
          >
            <option value="">Tous les types</option>
            <option value="Exploitation Agricole">Exploitation Agricole</option>
            <option value="Coopérative">Coopérative</option>
            <option value="Marché Local">Marché Local</option>
          </select>
        </div>
      </div>

      <div className="flex-1">
        <MapContainer
          center={[14.7167, -17.4677]}
          zoom={6}
          style={{ height: '100%', width: '100%' }}
        >
          <TileLayer
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            attribution='&copy; OpenStreetMap contributors'
          />
          {pois.map((poi) => (
            <Marker key={poi.id} position={[poi.latitude, poi.longitude]}>
              <Popup>
                <div className="p-2">
                  <h3 className="font-bold text-lg">{poi.name}</h3>
                  <p className="text-sm text-gray-600">{poi.type}</p>
                  <p className="text-sm mt-1">{poi.region}</p>
                </div>
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      </div>
    </div>
  )
}

export default MapView
