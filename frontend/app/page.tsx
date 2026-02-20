'use client';

/**
 * San Viceroy Survival Pass - Citizen App
 * Main page with map and quest system
 */

import { useState, useEffect } from 'react';
import dynamic from 'next/dynamic';
import { useWebSocket } from '@/lib/useWebSocket';
import QuestHUD from '@/components/QuestHUD';

// Dynamic import to avoid SSR issues with Mapbox
const Map = dynamic(() => import('@/components/Map'), {
  ssr: false,
  loading: () => (
    <div className="w-full h-screen bg-gray-900 flex items-center justify-center">
      <div className="text-white text-xl">Loading map...</div>
    </div>
  )
});

export default function CitizenApp() {
  const [clientId] = useState(() => `citizen_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`);
  const [currentLocation, setCurrentLocation] = useState({
    lat: parseFloat(process.env.NEXT_PUBLIC_MAP_CENTER_LAT || '40.7580'),
    lon: parseFloat(process.env.NEXT_PUBLIC_MAP_CENTER_LON || '-73.9855')
  });

  const {
    connected,
    currentQuest,
    completedQuests,
    error,
    sendLocation,
    requestQuest
  } = useWebSocket(clientId);

  // Send location updates when position changes
  useEffect(() => {
    if (connected) {
      sendLocation({
        lat: currentLocation.lat,
        lon: currentLocation.lon,
        assigned_zone: currentQuest?.assigned_zone
      });
    }
  }, [currentLocation, connected, currentQuest, sendLocation]);

  // Auto-send location updates every 3 seconds if quest is active
  useEffect(() => {
    if (!currentQuest || !connected) return;

    const interval = setInterval(() => {
      sendLocation({
        lat: currentLocation.lat,
        lon: currentLocation.lon,
        assigned_zone: currentQuest.assigned_zone
      });
    }, 3000);

    return () => clearInterval(interval);
  }, [currentQuest, connected, currentLocation, sendLocation]);

  const handleRequestQuest = () => {
    requestQuest(currentLocation, {
      age: 25,
      occupation: 'citizen'
    });
  };

  const handleLocationChange = (lat: number, lon: number) => {
    setCurrentLocation({ lat, lon });
  };

  return (
    <div className="relative w-full h-screen overflow-hidden bg-black">
      {/* Map Layer */}
      <Map
        onLocationChange={handleLocationChange}
        currentQuest={currentQuest}
        safeZones={[
          { name: 'Downtown Shelter', lat: 40.7128, lon: -74.0060, capacity: 1000 },
          { name: 'North Armory', lat: 40.7489, lon: -73.9680, capacity: 1000 },
          { name: 'East Community Center', lat: 40.7282, lon: -73.9942, capacity: 1000 }
        ]}
      />

      {/* HUD Overlay */}
      <QuestHUD
        currentQuest={currentQuest}
        completedQuests={completedQuests}
        onRequestQuest={handleRequestQuest}
        connected={connected}
      />

      {/* Error Toast */}
      {error && (
        <div className="absolute bottom-4 left-1/2 transform -translate-x-1/2 bg-red-600 text-white px-6 py-3 rounded-lg shadow-lg">
          ❌ {error}
        </div>
      )}

      {/* Debug Info (Remove in production) */}
      <div className="absolute bottom-4 left-4 bg-black/80 text-green-400 px-3 py-2 rounded font-mono text-xs max-w-xs">
        <div>Client: {clientId}</div>
        <div>Location: {currentLocation.lat.toFixed(4)}, {currentLocation.lon.toFixed(4)}</div>
        {currentQuest && <div>Quest: {currentQuest.assigned_zone}</div>}
      </div>
    </div>
  );
}
