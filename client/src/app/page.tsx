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

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

interface TimeseriesPoint {
  bucket: string;
  count: number;
}

function App() {
  const [realtime, setRealtime] = useState<Record<string, number>>({});
  const [timeseries, setTimeseries] = useState<TimeseriesPoint[]>([]);

  useEffect(() => {
    const fetchData = async () => {
      const r = await fetch("http://127.0.0.1:8000/realtime").then(res => res.json());
      const t = await fetch("http://127.0.0.1:8000/timeseries").then(res => res.json());
      setRealtime(r.counters);
      setTimeseries(t);
    };

    fetchData();
    const interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="p-6 bg-gray-100 min-h-screen">
      <h1 className="text-3xl font-bold mb-6 text-gray-800">📊 Analytics Dashboard</h1>

      {/* Realtime Counters */}
      <section className="mb-8">
        <h2 className="text-xl font-semibold mb-4 text-gray-700">Realtime Counters</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
          {Object.entries(realtime).map(([key, value]) => (
            <div
              key={key}
              className="bg-white rounded-lg shadow p-4 flex flex-col items-center justify-center"
            >
              <span className="text-gray-500 text-sm">{key}</span>
              <span className="text-2xl font-bold text-gray-800">{value}</span>
            </div>
          ))}
        </div>
      </section>

      {/* Timeseries Chart */}
      <section>
        <h2 className="text-xl font-semibold mb-4 text-gray-700">Events Over Time</h2>
        <div className="bg-white rounded-lg shadow p-4">
          <Line
            data={{
              labels: timeseries.map(r => r.bucket),
              datasets: [
                {
                  label: "Events",
                  data: timeseries.map(r => r.count),
                  borderColor: "#3B82F6", // Tailwind blue-500
                  backgroundColor: "rgba(59, 130, 246, 0.1)",
                  borderWidth: 2,
                  tension: 0.4,
                },
              ],
            }}
            options={{
              responsive: true,
              plugins: {
                legend: {
                  display: true,
                  position: "top",
                },
              },
              scales: {
                y: {
                  beginAtZero: true,
                  ticks: { stepSize: 1 },
                },
              },
            }}
          />
        </div>
      </section>
    </div>
  );
}

export default App;
