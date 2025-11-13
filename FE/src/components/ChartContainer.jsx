import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  ArcElement,
  RadialLinearScale,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar, Line, Doughnut, Pie, PolarArea, Radar, Scatter, Bubble } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  ArcElement,
  RadialLinearScale,
  Title,
  Tooltip,
  Legend
);

const ChartContainer = ({ chartData, chartId }) => {
  if (!chartData) return null;

  const renderChart = () => {
    const options = {
      responsive: true,
      plugins: {
        legend: {
          position: 'top',
        },
        title: {
          display: true,
          text: chartData.title,
        },
      },
      maintainAspectRatio: false,
    };

    switch (chartData.type) {
      case 'bar':
        return <Bar data={chartData.data} options={options} />;
      case 'line':
        return <Line data={chartData.data} options={options} />;
      case 'doughnut':
        return <Doughnut data={chartData.data} options={options} />;
      case 'pie':
        return <Pie data={chartData.data} options={options} />;
      case 'polarArea':
        return <PolarArea data={chartData.data} options={options} />;
      case 'radar':
        return <Radar data={chartData.data} options={options} />;
      case 'scatter':
        return <Scatter data={chartData.data} options={options} />;
      case 'bubble':
        return <Bubble data={chartData.data} options={options} />;
      default:
        return <Bar data={chartData.data} options={options} />;
    }
  };

  return (
    <div className="col-xl-6 col-lg-6 mb-4">
      <div className="card shadow h-100">
        <div className="card-body">
          <div style={{ height: '300px' }}>
            {renderChart()}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChartContainer;