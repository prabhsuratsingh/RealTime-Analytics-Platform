"use client";

import React, { useEffect, useState } from "react";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

export default function App() {
  const [realtime, setRealtime] = useState<Record<string, number>>({});
  const [timeseries, setTimeseries] = useState<any[]>([]);
  const [topEvents, setTopEvents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);

  const fetchData = async () => {
    try {
      const [r, t, a] = await Promise.all([
        fetch("http://localhost:8000/realtime").then((res) => res.json()),
        fetch("http://localhost:8000/timeseries").then((res) => res.json()),
        fetch("http://localhost:8000/analytics/top-events").then((res) => res.json()),
      ]);

      setRealtime(r.counters);
      setTimeseries(t.reverse());
      setTopEvents(a);
      setLastUpdated(new Date());
      setLoading(false);
    } catch (err) {
      console.error("Error fetching data:", err);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const chartData = {
    labels: timeseries.map((r) => new Date(r.bucket).toLocaleTimeString()),
    datasets: [
      {
        label: "Events per Minute",
        data: timeseries.map((r) => r.count),
        borderWidth: 2,
        fill: false,
        tension: 0.3,
      },
    ],
  };

  return (
    <div className="min-h-screen bg-gray-50 text-gray-800 p-6">
      <header className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold">📊 Real-Time Analytics Dashboard</h1>
        {lastUpdated && (
          <span className="text-sm text-gray-500">
            Updated {lastUpdated.toLocaleTimeString()}
          </span>
        )}
      </header>

      {loading ? (
        <div className="text-center text-gray-600 mt-20">Loading data...</div>
      ) : (
        <div className="space-y-8">
          <section>
            <h2 className="text-xl font-semibold mb-3">Realtime Counters</h2>
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
              {Object.entries(realtime).map(([key, value]) => (
                <div
                  key={key}
                  className="bg-white rounded-lg shadow p-4 flex flex-col items-center justify-center"
                >
                  <div className="text-lg font-medium text-gray-600">{key.replace("count:", "")}</div>
                  <div className="text-2xl font-bold text-indigo-600">{value}</div>
                </div>
              ))}
            </div>
          </section>

          <section>
            <h2 className="text-xl font-semibold mb-3">Events Over Time</h2>
            <div className="bg-white p-4 rounded-lg shadow">
              <Line data={chartData} options={{ responsive: true, plugins: { legend: { display: true } } }} />
            </div>
          </section>

          <section>
            <h2 className="text-xl font-semibold mb-3">Top Events (Last Hour)</h2>
            <div className="bg-white rounded-lg shadow overflow-hidden">
              <table className="min-w-full text-sm text-left">
                <thead className="bg-gray-100 text-gray-700 uppercase text-xs">
                  <tr>
                    <th className="px-4 py-2">Event Type</th>
                    <th className="px-4 py-2">Count</th>
                  </tr>
                </thead>
                <tbody>
                  {topEvents.map((e, i) => (
                    <tr key={i} className="border-t hover:bg-gray-50">
                      <td className="px-4 py-2 font-medium">{e.event_type}</td>
                      <td className="px-4 py-2">{e.count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
