'use client';

/**
 * Mapbox GL JS Component
 * Real-time map with citizen tracking and safe zone visualization
 */

import { useEffect, useRef, useState } from 'react';
import mapboxgl from 'mapbox-gl';
import 'mapbox-gl/dist/mapbox-gl.css';

interface MapProps {
  onLocationChange?: (lat: number, lon: number) => void;
  currentQuest?: any;
  safeZones?: any[];
}

export default function Map({ onLocationChange, currentQuest, safeZones }: MapProps) {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<mapboxgl.Map | null>(null);
  const userMarkerRef = useRef<mapboxgl.Marker | null>(null);

  const [userLocation, setUserLocation] = useState<[number, number]>([
    parseFloat(process.env.NEXT_PUBLIC_MAP_CENTER_LON || '-73.9855'),
    parseFloat(process.env.NEXT_PUBLIC_MAP_CENTER_LAT || '40.7580')
  ]);

  useEffect(() => {
    if (!mapContainerRef.current) return;

    const mapboxToken = process.env.NEXT_PUBLIC_MAPBOX_TOKEN;

    if (!mapboxToken || mapboxToken === 'your_mapbox_token_here') {
      console.warn('⚠️ Mapbox token not configured. Using fallback.');
      return;
    }

    mapboxgl.accessToken = mapboxToken;

    // Initialize map
    const map = new mapboxgl.Map({
      container: mapContainerRef.current,
      style: 'mapbox://styles/mapbox/dark-v11', // GTA-style dark theme
      center: userLocation,
      zoom: 13,
      pitch: 45, // 3D effect
      bearing: 0
    });

    mapRef.current = map;

    map.on('load', () => {
      console.log('✅ Map loaded');

      // Add 3D buildings layer (GTA effect)
      const layers = map.getStyle().layers;
      const labelLayerId = layers?.find(
        (layer) => layer.type === 'symbol' && layer.layout?.['text-field']
      )?.id;

      map.addLayer(
        {
          id: '3d-buildings',
          source: 'composite',
          'source-layer': 'building',
          filter: ['==', 'extrude', 'true'],
          type: 'fill-extrusion',
          minzoom: 15,
          paint: {
            'fill-extrusion-color': '#444',
            'fill-extrusion-height': [
              'interpolate',
              ['linear'],
              ['zoom'],
              15,
              0,
              15.05,
              ['get', 'height']
            ],
            'fill-extrusion-base': [
              'interpolate',
              ['linear'],
              ['zoom'],
              15,
              0,
              15.05,
              ['get', 'min_height']
            ],
            'fill-extrusion-opacity': 0.6
          }
        },
        labelLayerId
      );

      // Add safe zones
      if (safeZones) {
        safeZones.forEach((zone) => {
          addSafeZoneMarker(map, zone);
        });
      }
    });

    // Add user location marker
    const userMarker = new mapboxgl.Marker({
      color: '#00ff00',
      draggable: true
    })
      .setLngLat(userLocation)
      .addTo(map);

    userMarkerRef.current = userMarker;

    // Handle marker drag
    userMarker.on('dragend', () => {
      const lngLat = userMarker.getLngLat();
      setUserLocation([lngLat.lng, lngLat.lat]);
      if (onLocationChange) {
        onLocationChange(lngLat.lat, lngLat.lng);
      }
    });

    // Cleanup
    return () => {
      map.remove();
    };
  }, []);

  // Update user marker when location changes
  useEffect(() => {
    if (userMarkerRef.current) {
      userMarkerRef.current.setLngLat(userLocation);
    }
  }, [userLocation]);

  // Add quest route when quest is active
  useEffect(() => {
    if (!mapRef.current || !currentQuest) return;

    const map = mapRef.current;
    const targetLon = currentQuest.zone_data.lon;
    const targetLat = currentQuest.zone_data.lat;

    // Draw route line
    if (map.getSource('route')) {
      map.removeLayer('route');
      map.removeSource('route');
    }

    map.addSource('route', {
      type: 'geojson',
      data: {
        type: 'Feature',
        properties: {},
        geometry: {
          type: 'LineString',
          coordinates: [
            userLocation,
            [targetLon, targetLat]
          ]
        }
      }
    });

    map.addLayer({
      id: 'route',
      type: 'line',
      source: 'route',
      layout: {
        'line-join': 'round',
        'line-cap': 'round'
      },
      paint: {
        'line-color': '#00ff00',
        'line-width': 3,
        'line-opacity': 0.8,
        'line-dasharray': [2, 2]
      }
    });

    // Fit bounds to show both user and target
    const bounds = new mapboxgl.LngLatBounds()
      .extend(userLocation)
      .extend([targetLon, targetLat]);

    map.fitBounds(bounds, {
      padding: 100,
      duration: 1000
    });
  }, [currentQuest, userLocation]);

  // Simulate GPS updates (for demo)
  useEffect(() => {
    if (!currentQuest) return;

    const interval = setInterval(() => {
      // Simulate movement towards target
      const targetLon = currentQuest.zone_data.lon;
      const targetLat = currentQuest.zone_data.lat;

      setUserLocation(prev => {
        const [lon, lat] = prev;
        const deltaLon = (targetLon - lon) * 0.02;
        const deltaLat = (targetLat - lat) * 0.02;

        const newLon = lon + deltaLon;
        const newLat = lat + deltaLat;

        if (onLocationChange) {
          onLocationChange(newLat, newLon);
        }

        return [newLon, newLat];
      });
    }, 2000); // Update every 2 seconds

    return () => clearInterval(interval);
  }, [currentQuest, onLocationChange]);

  return (
    <div className="relative w-full h-full">
      <div ref={mapContainerRef} className="w-full h-full" />

      {/* Map overlay UI */}
      <div className="absolute top-4 left-4 bg-black/80 text-green-400 px-4 py-2 rounded font-mono text-sm">
        📍 Location: {userLocation[1].toFixed(4)}, {userLocation[0].toFixed(4)}
      </div>
    </div>
  );
}

function addSafeZoneMarker(map: mapboxgl.Map, zone: any) {
  const el = document.createElement('div');
  el.className = 'safe-zone-marker';
  el.style.width = '30px';
  el.style.height = '30px';
  el.style.backgroundImage = 'url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAiIGhlaWdodD0iMzAiIHZpZXdCb3g9IjAgMCAzMCAzMCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48Y2lyY2xlIGN4PSIxNSIgY3k9IjE1IiByPSIxNCIgZmlsbD0iIzAwZmYwMCIgZmlsbC1vcGFjaXR5PSIwLjMiIHN0cm9rZT0iIzAwZmYwMCIgc3Ryb2tlLXdpZHRoPSIyIi8+PC9zdmc+)';
  el.style.backgroundSize = 'contain';
  el.style.cursor = 'pointer';

  new mapboxgl.Marker(el)
    .setLngLat([zone.lon, zone.lat])
    .setPopup(
      new mapboxgl.Popup({ offset: 25 })
        .setHTML(`
          <div style="color: #000; padding: 8px;">
            <h3 style="font-weight: bold; margin-bottom: 4px;">${zone.name}</h3>
            <p style="font-size: 12px;">Capacity: ${zone.capacity}</p>
          </div>
        `)
    )
    .addTo(map);
}
