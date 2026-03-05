import React, { useEffect, useState } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';
import { Line } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

const TrafficChart = () => {
  const [data, setData] = useState({
    labels: Array(20).fill(''),
    datasets: [
      {
        label: 'Normal Traffic',
        data: Array(20).fill(0),
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        tension: 0.4,
        fill: true,
      },
      {
        label: 'Anomalies Detected',
        data: Array(20).fill(0),
        borderColor: 'rgb(239, 68, 68)',
        backgroundColor: 'rgba(239, 68, 68, 0.1)',
        tension: 0.4,
        fill: true,
      },
    ],
  });

  const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const res = await fetch(`${API_URL}/dashboard/stats`);
        if (res.ok) {
          const stats = await res.json();

          setData(prev => {
            const newLabels = [...prev.labels.slice(1), new Date().toLocaleTimeString().split(' ')[0]];

            // Simulating real-time graph points based on totals
            // In a real app, the backend would provide time-series data
            const normal = (stats.total_requests % 100) + Math.random() * 10;
            const anomaly = (stats.suspicious_requests % 20) + Math.random() * 5;

            const newNormal = [...prev.datasets[0].data.slice(1), normal];
            const newAnomalies = [...prev.datasets[1].data.slice(1), anomaly];

            return {
              labels: newLabels,
              datasets: [
                { ...prev.datasets[0], data: newNormal },
                { ...prev.datasets[1], data: newAnomalies },
              ],
            };
          });
        }
      } catch (e) {
        console.error("Error fetching stats for chart", e);
      }
    }, 2000); // update every 2 seconds

    return () => clearInterval(interval);
  }, []);

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    animation: {
      duration: 500,
    },
    scales: {
      y: {
        beginAtZero: true,
        grid: {
          color: 'rgba(148, 163, 184, 0.1)',
        },
      },
      x: {
        grid: {
          display: false,
        },
      },
    },
    plugins: {
      legend: {
        position: 'top',
        labels: {
          color: 'rgb(148, 163, 184)',
        },
      },
    },
  };

  return <Line options={options} data={data} />;
};

export default TrafficChart;
