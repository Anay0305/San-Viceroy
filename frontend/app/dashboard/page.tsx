'use client';

/**
 * Authority Dashboard
 * For hackathon demo - shows load balancer decisions in real-time
 */

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

interface ZoneData {
  name: string;
  lat: string;
  lon: string;
  capacity: string;
  current_load: string;
}

export default function AuthorityDashboard() {
  const [zones, setZones] = useState<Record<string, ZoneData>>({});
  const [totalCitizens, setTotalCitizens] = useState(0);
  const [isLoading, setIsLoading] = useState(true);

  // Fetch zone data from backend
  useEffect(() => {
    const fetchZones = async () => {
      try {
        const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
        const response = await fetch(`${apiUrl}/api/zones`);
        const data = await response.json();
        setZones(data);

        // Calculate total citizens
        const total = Object.values(data).reduce(
          (sum, zone: any) => sum + parseInt(zone.current_load || '0'),
          0
        );
        setTotalCitizens(total);
        setIsLoading(false);
      } catch (error) {
        console.error('Failed to fetch zones:', error);
      }
    };

    fetchZones();
    const interval = setInterval(fetchZones, 2000); // Update every 2 seconds

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-black to-gray-900 text-white p-8">
      {/* Header */}
      <motion.div
        initial={{ y: -50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        className="mb-8"
      >
        <h1 className="text-5xl font-black mb-2 bg-gradient-to-r from-red-500 to-orange-500 bg-clip-text text-transparent">
          SAN VICEROY AUTHORITY DASHBOARD
        </h1>
        <p className="text-gray-400 text-lg">
          Real-time crowd distribution monitoring • Load Balancer Status: ACTIVE
        </p>
      </motion.div>

      {/* Crisis Alert */}
      <motion.div
        animate={{ opacity: [1, 0.7, 1] }}
        transition={{ duration: 2, repeat: Infinity }}
        className="bg-red-900/50 border-2 border-red-500 rounded-lg p-4 mb-8"
      >
        <div className="flex items-center gap-4">
          <span className="text-4xl">🚨</span>
          <div>
            <h2 className="text-red-400 font-bold text-xl">EMERGENCY ACTIVE</h2>
            <p className="text-red-200">Chemical Leak - Downtown Area - All citizens evacuating</p>
          </div>
        </div>
      </motion.div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <StatCard
          title="TOTAL ACTIVE CITIZENS"
          value={totalCitizens}
          icon="👥"
          color="blue"
        />
        <StatCard
          title="SAFE ZONES"
          value={Object.keys(zones).length}
          icon="🏢"
          color="green"
        />
        <StatCard
          title="LOAD BALANCED"
          value={`${Math.round((totalCitizens / 3000) * 100)}%`}
          icon="⚖️"
          color="yellow"
        />
        <StatCard
          title="SYSTEM STATUS"
          value="OPERATIONAL"
          icon="✅"
          color="green"
        />
      </div>

      {/* Zone Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {Object.entries(zones).map(([zoneId, zone]) => {
          const capacity = parseInt(zone.capacity);
          const load = parseInt(zone.current_load || '0');
          const percentage = (load / capacity) * 100;

          let statusColor = 'green';
          let statusText = 'OPTIMAL';
          if (percentage > 70) {
            statusColor = 'red';
            statusText = 'CRITICAL';
          } else if (percentage > 40) {
            statusColor = 'yellow';
            statusText = 'MODERATE';
          }

          return (
            <motion.div
              key={zoneId}
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{ delay: 0.1 * parseInt(zoneId.split('_')[1] || '0') }}
              className="bg-gray-800/50 border border-gray-700 rounded-xl p-6 hover:border-gray-600 transition-all"
            >
              {/* Zone Header */}
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-2xl font-bold text-white mb-1">{zone.name}</h3>
                  <p className="text-gray-400 text-sm">
                    📍 {parseFloat(zone.lat).toFixed(4)}, {parseFloat(zone.lon).toFixed(4)}
                  </p>
                </div>
                <div
                  className={`px-3 py-1 rounded-full text-xs font-bold ${
                    statusColor === 'green'
                      ? 'bg-green-500/20 text-green-400'
                      : statusColor === 'yellow'
                      ? 'bg-yellow-500/20 text-yellow-400'
                      : 'bg-red-500/20 text-red-400'
                  }`}
                >
                  {statusText}
                </div>
              </div>

              {/* Capacity Stats */}
              <div className="mb-4">
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-gray-400">Capacity</span>
                  <span className="text-white font-bold">
                    {load} / {capacity}
                  </span>
                </div>

                {/* Progress Bar */}
                <div className="w-full bg-gray-700 rounded-full h-4 overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${percentage}%` }}
                    transition={{ duration: 0.5 }}
                    className={`h-full ${
                      statusColor === 'green'
                        ? 'bg-green-500'
                        : statusColor === 'yellow'
                        ? 'bg-yellow-500'
                        : 'bg-red-500'
                    }`}
                  />
                </div>

                <p className="text-right text-sm mt-1 text-gray-400">
                  {percentage.toFixed(1)}% full
                </p>
              </div>

              {/* Load Balancer Decision */}
              <div className="bg-black/40 rounded-lg p-3">
                <p className="text-xs text-gray-400 mb-1">LOAD BALANCER PRIORITY</p>
                <div className="flex items-center gap-2">
                  {percentage < 30 && (
                    <>
                      <span className="text-green-400 text-xl">⬆️</span>
                      <span className="text-green-400 font-bold">HIGH PRIORITY</span>
                      <span className="text-sm text-gray-400">(2000 pts)</span>
                    </>
                  )}
                  {percentage >= 30 && percentage < 70 && (
                    <>
                      <span className="text-yellow-400 text-xl">➡️</span>
                      <span className="text-yellow-400 font-bold">MEDIUM</span>
                      <span className="text-sm text-gray-400">(1000 pts)</span>
                    </>
                  )}
                  {percentage >= 70 && (
                    <>
                      <span className="text-red-400 text-xl">⬇️</span>
                      <span className="text-red-400 font-bold">DISCOURAGED</span>
                      <span className="text-sm text-gray-400">(500 pts)</span>
                    </>
                  )}
                </div>
              </div>
            </motion.div>
          );
        })}
      </div>

      {/* Load Balancer Algorithm Visualization */}
      <motion.div
        initial={{ opacity: 0, y: 50 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
        className="mt-8 bg-gray-800/50 border border-gray-700 rounded-xl p-6"
      >
        <h2 className="text-2xl font-bold mb-4">🧠 LOAD BALANCER ALGORITHM</h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <AlgoStep
            number={1}
            title="Calculate Load"
            description="Count citizens assigned to each zone"
          />
          <AlgoStep
            number={2}
            title="Score Zones"
            description="Load % × 100 + Distance × 2"
          />
          <AlgoStep
            number={3}
            title="Assign Optimal"
            description="Lowest score wins, adjust rewards"
          />
        </div>

        <div className="mt-6 bg-black/40 rounded-lg p-4 font-mono text-sm">
          <div className="text-green-400 mb-2">// Physical Least-Connections Algorithm</div>
          <div className="text-gray-400">
            if (load_percentage &gt; 0.7) {'{'} <br />
            &nbsp;&nbsp;reward = 500 <span className="text-yellow-400">// Discourage</span> <br />
            {'}'} else if (load_percentage &lt; 0.3) {'{'} <br />
            &nbsp;&nbsp;reward = 2000 <span className="text-yellow-400">// Incentivize</span> <br />
            {'}'}
          </div>
        </div>
      </motion.div>

      {/* Footer */}
      <div className="mt-8 text-center text-gray-500 text-sm">
        <p>San Viceroy Survival Pass • Authority Dashboard v1.0</p>
        <p className="mt-1">"Saving lives through gamification"</p>
      </div>
    </div>
  );
}

function StatCard({
  title,
  value,
  icon,
  color
}: {
  title: string;
  value: string | number;
  icon: string;
  color: 'blue' | 'green' | 'yellow' | 'red';
}) {
  const colors = {
    blue: 'from-blue-600 to-blue-800',
    green: 'from-green-600 to-green-800',
    yellow: 'from-yellow-600 to-yellow-800',
    red: 'from-red-600 to-red-800'
  };

  return (
    <motion.div
      whileHover={{ scale: 1.05 }}
      className={`bg-gradient-to-br ${colors[color]} rounded-lg p-6 border border-white/10`}
    >
      <div className="text-4xl mb-2">{icon}</div>
      <h3 className="text-white/70 text-xs font-bold mb-1">{title}</h3>
      <p className="text-white text-3xl font-black">{value}</p>
    </motion.div>
  );
}

function AlgoStep({
  number,
  title,
  description
}: {
  number: number;
  title: string;
  description: string;
}) {
  return (
    <div className="bg-black/40 rounded-lg p-4">
      <div className="flex items-center gap-3 mb-2">
        <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center font-bold">
          {number}
        </div>
        <h3 className="text-white font-bold">{title}</h3>
      </div>
      <p className="text-gray-400 text-sm">{description}</p>
    </div>
  );
}
