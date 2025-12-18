# API Documentation

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

All authenticated endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <token>
```

### Obtain Token

**POST** `/auth/token`

```bash
curl -X POST http://localhost:8000/api/v1/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

## POIs

### List POIs

**GET** `/pois`

Query Parameters:
- `type` (optional): Filter by POI type
- `region` (optional): Filter by region
- `search` (optional): Search by name
- `skip` (default: 0): Pagination offset
- `limit` (default: 100): Items per page

Example:
```bash
curl http://localhost:8000/api/v1/pois?type=Exploitation%20Agricole&region=Dakar
```

### Create POI

**POST** `/pois`

Requires authentication.

```bash
curl -X POST http://localhost:8000/api/v1/pois \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ferme Bio Dakar",
    "type": "Exploitation Agricole",
    "region": "Dakar",
    "latitude": 14.7167,
    "longitude": -17.4677,
    "surface_hectares": 15.5,
    "production_tonnes": 120
  }'
```

### Get Statistics

**GET** `/pois/stats`

```bash
curl http://localhost:8000/api/v1/pois/stats
```

Response:
```json
{
  "total_pois": 125,
  "by_type": {
    "Exploitation Agricole": 56,
    "Coopérative": 31
  },
  "by_region": {
    "Dakar": 32,
    "Thiès": 28
  },
  "total_production_tonnes": 2450.5
}
```

## Routes

### Calculate Route

**POST** `/routes/calculate`

```bash
curl -X POST http://localhost:8000/api/v1/routes/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "waypoints": [
      {"latitude": 14.7167, "longitude": -17.4677},
      {"latitude": 14.7500, "longitude": -17.4000}
    ],
    "vehicle": "car"
  }'
```

### Optimize Multi-Stop Route

**POST** `/routes/optimize`

```bash
curl -X POST http://localhost:8000/api/v1/routes/optimize \
  -H "Content-Type: application/json" \
  -d '{
    "depot_poi_id": 1,
    "stop_poi_ids": [5, 12, 18],
    "return_to_depot": true
  }'
```

## Analytics

### Get Clusters

**GET** `/analytics/clusters?poi_type=Exploitation%20Agricole&region=Dakar`

### Accessibility Analysis

**GET** `/analytics/accessibility?poi_type=Marché%20Local&max_distance_km=20`

### Hotspots

**GET** `/analytics/hotspots?poi_type=Coopérative&grid_size_km=10`
