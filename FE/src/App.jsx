import React, { useState, useEffect } from 'react';
import 'bootstrap/dist/css/bootstrap.min.css';
import './App.css';
import KpiCards from './components/KpiCards';
import ChartContainer from './components/ChartContainer';
import DataTable from './components/DataTable';
import Chatbot from './components/Chatbot';
import { dashboardAPI } from './services/api';

function App() {
  const [kpiData, setKpiData] = useState(null);
  const [chartsData, setChartsData] = useState({});
  const [employees, setEmployees] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('dashboard');

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [kpiResponse, chartsResponse, employeesResponse] = await Promise.all([
          dashboardAPI.getKPI(),
          dashboardAPI.getCharts(),
          dashboardAPI.getEmployees()
        ]);
        
        setKpiData(kpiResponse.data);
        setChartsData(chartsResponse.data);
        setEmployees(employeesResponse.data);
      } catch (error) {
        console.error('Error fetching data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="d-flex justify-content-center align-items-center min-vh-100">
        <div className="spinner-border text-primary" role="status">
          <span className="visually-hidden">Loading...</span>
        </div>
      </div>
    );
  }

  const chartIds = Object.keys(chartsData);

  return (
    <div className="container-fluid">
      {/* Header */}
      <div className="d-sm-flex align-items-center justify-content-between mb-4">
        <h1 className="h3 mb-0 text-gray-800">Employee Analytics Dashboard</h1>
        <div>
          <button className="btn btn-sm btn-primary shadow-sm me-2">
            <i className="fas fa-download fa-sm text-white-50"></i> Export Data
          </button>
          <button className="btn btn-sm btn-info shadow-sm">
            <i className="fas fa-sync fa-sm text-white-50"></i> Refresh
          </button>
        </div>
      </div>

      {/* Navigation Tabs */}
      <ul className="nav nav-tabs mb-4">
        <li className="nav-item">
          <button 
            className={`nav-link ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            <i className="fas fa-chart-bar me-2"></i>Dashboard
          </button>
        </li>
        <li className="nav-item">
          <button 
            className={`nav-link ${activeTab === 'employees' ? 'active' : ''}`}
            onClick={() => setActiveTab('employees')}
          >
            <i className="fas fa-users me-2"></i>Employee Data
          </button>
        </li>
      </ul>

      {activeTab === 'dashboard' && (
        <>
          {/* KPI Cards */}
          <KpiCards kpiData={kpiData} />

          {/* Charts Grid */}
          <div className="row">
            {chartIds.map((chartId) => (
              <ChartContainer
                key={chartId}
                chartId={chartId}
                chartData={chartsData[chartId]}
              />
            ))}
          </div>
        </>
      )}

      {activeTab === 'employees' && (
        <DataTable employees={employees} />
      )}

      {/* Chatbot */}
      <Chatbot />
    </div>
  );
}

export default App;