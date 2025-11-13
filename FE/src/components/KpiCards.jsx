import React from 'react';

const KpiCards = ({ kpiData }) => {
  const cards = [
    {
      title: 'Total Employees',
      value: kpiData?.total_employees || 0,
      icon: '👥',
      color: 'primary',
      description: 'Current workforce size'
    },
    {
      title: 'Active Employees',
      value: kpiData?.active_employees || 0,
      icon: '✅',
      color: 'success',
      description: 'Currently working'
    },
    {
      title: 'Avg Hours/Week',
      value: kpiData?.avg_hours || 0,
      icon: '⏰',
      color: 'info',
      description: 'Weekly average'
    },
    {
      title: 'Productivity Score',
      value: `${kpiData?.productivity_score || 0}%`,
      icon: '📈',
      color: 'warning',
      description: 'Overall efficiency'
    }
  ];

  return (
    <div className="row mb-4">
      {cards.map((card, index) => (
        <div key={index} className="col-xl-3 col-md-6 mb-4">
          <div className={`card border-left-${card.color} shadow h-100 py-2`}>
            <div className="card-body">
              <div className="row no-gutters align-items-center">
                <div className="col mr-2">
                  <div className="text-xs font-weight-bold text-primary text-uppercase mb-1">
                    {card.title}
                  </div>
                  <div className="h5 mb-0 font-weight-bold text-gray-800">
                    {card.value}
                  </div>
                  <div className="text-xs text-muted mt-1">
                    {card.description}
                  </div>
                </div>
                <div className="col-auto">
                  <div className="h2 text-gray-300">{card.icon}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default KpiCards;