import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import '../styles/analytics.css';

const Analytics = ({ user }) => {
  const [analyticsData, setAnalyticsData] = useState({
    reported: 0,
    in_progress: 0,
    resolved: 0,
    categories: [],
    total: 0,
    response_rate: 0
  });
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Chart colors matching CivicVoice theme
  const COLORS = {
    reported: '#f59e0b',
    in_progress: '#3b82f6',
    resolved: '#10b981'
  };

  const fetchAnalytics = async (category = 'all') => {
    try {
      setLoading(true);
      setError(null);

      const url = category === 'all' 
        ? 'http://localhost:5000/api/analytics'
        : `http://localhost:5000/api/analytics?category=${encodeURIComponent(category)}`;

      const response = await fetch(url, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setAnalyticsData(data);
    } catch (err) {
      console.error('Error fetching analytics:', err);
      setError('Failed to load analytics data. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics(selectedCategory);
  }, [selectedCategory]);

  const handleCategoryChange = (e) => {
    setSelectedCategory(e.target.value);
  };

  const handleRefresh = () => {
    fetchAnalytics(selectedCategory);
  };

  // Prepare chart data
  const chartData = [
    { name: 'Reported', value: analyticsData.reported, color: COLORS.reported },
    { name: 'In Progress', value: analyticsData.in_progress, color: COLORS.in_progress },
    { name: 'Resolved', value: analyticsData.resolved, color: COLORS.resolved }
  ].filter(item => item.value > 0);

  // Custom tooltip for chart
  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0];
      return (
        <div className="analytics-custom-tooltip">
          <p className="analytics-tooltip-label">{data.name}</p>
          <p className="analytics-tooltip-value">
            {data.value} issues ({((data.value / analyticsData.total) * 100).toFixed(1)}%)
          </p>
        </div>
      );
    }
    return null;
  };

  // Custom legend
  const CustomLegend = ({ payload }) => {
    return (
      <div className="analytics-custom-legend">
        {payload.map((entry, index) => (
          <div key={`legend-${index}`} className="analytics-legend-item">
            <span 
              className="analytics-legend-color" 
              style={{ backgroundColor: entry.color }}
            ></span>
            <span className="analytics-legend-text">
              {entry.value}: <strong>{entry.payload.value}</strong>
            </span>
          </div>
        ))}
      </div>
    );
  };

  if (loading && !analyticsData.total) {
    return (
      <div className="analytics-container">
        <div className="analytics-loading">
          <div className="analytics-spinner"></div>
          <p>Loading analytics...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="analytics-container">
      {/* Header Section */}
      <div className="analytics-header">
        <div className="analytics-header-content">
          <h1 className="analytics-title">📊 Issue Analytics Dashboard</h1>
          <p className="analytics-subtitle">
            Real-time insights into community issues and resolution progress
          </p>
        </div>
        <button 
          className="analytics-refresh-btn" 
          onClick={handleRefresh}
          disabled={loading}
        >
          🔄 Refresh
        </button>
      </div>

      {/* Filter Section */}
      <div className="analytics-filter-card">
        <label className="analytics-filter-label">Filter by Category:</label>
        <select 
          className="analytics-filter-select"
          value={selectedCategory}
          onChange={handleCategoryChange}
          disabled={loading}
        >
          <option value="all">All Categories</option>
          {analyticsData.categories.map((category, index) => (
            <option key={index} value={category}>
              {category}
            </option>
          ))}
        </select>
        {selectedCategory !== 'all' && (
          <button 
            className="analytics-clear-filter-btn"
            onClick={() => setSelectedCategory('all')}
          >
            ✕ Clear Filter
          </button>
        )}
      </div>

      {error && (
        <div className="analytics-error">
          <p>{error}</p>
          <button onClick={handleRefresh} className="analytics-retry-btn">
            Try Again
          </button>
        </div>
      )}

      {/* Stats Overview Cards */}
      <div className="analytics-stats-grid">
        <div className="analytics-stat-card reported">
          <div className="analytics-stat-icon">📋</div>
          <div className="analytics-stat-content">
            <h3 className="analytics-stat-number">{analyticsData.reported}</h3>
            <p className="analytics-stat-label">Reported</p>
          </div>
        </div>
        
        <div className="analytics-stat-card in-progress">
          <div className="analytics-stat-icon">⚙️</div>
          <div className="analytics-stat-content">
            <h3 className="analytics-stat-number">{analyticsData.in_progress}</h3>
            <p className="analytics-stat-label">In Progress</p>
          </div>
        </div>
        
        <div className="analytics-stat-card resolved">
          <div className="analytics-stat-icon">✅</div>
          <div className="analytics-stat-content">
            <h3 className="analytics-stat-number">{analyticsData.resolved}</h3>
            <p className="analytics-stat-label">Resolved</p>
          </div>
        </div>
        
        <div className="analytics-stat-card total">
          <div className="analytics-stat-icon">📈</div>
          <div className="analytics-stat-content">
            <h3 className="analytics-stat-number">{analyticsData.response_rate}%</h3>
            <p className="analytics-stat-label">Resolution Rate</p>
          </div>
        </div>
      </div>

      {/* Chart Section */}
      <div className="analytics-chart-section">
        <div className="analytics-chart-card">
          <h2 className="analytics-chart-title">
            Issue Status Distribution
            {selectedCategory !== 'all' && (
              <span className="analytics-chart-subtitle"> - {selectedCategory}</span>
            )}
          </h2>
          
          {analyticsData.total === 0 ? (
            <div className="analytics-no-data">
              <div className="analytics-no-data-icon">📊</div>
              <p>No issues found for the selected category</p>
              {selectedCategory !== 'all' && (
                <button 
                  className="analytics-view-all-btn"
                  onClick={() => setSelectedCategory('all')}
                >
                  View All Categories
                </button>
              )}
            </div>
          ) : (
            <div className="analytics-chart-wrapper">
              <ResponsiveContainer width="100%" height={400}>
                <PieChart>
                  <Pie
                    data={chartData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                    outerRadius={120}
                    fill="#8884d8"
                    dataKey="value"
                    animationBegin={0}
                    animationDuration={800}
                  >
                    {chartData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip content={<CustomTooltip />} />
                  <Legend content={<CustomLegend />} />
                </PieChart>
              </ResponsiveContainer>
              
              <div className="analytics-chart-summary">
                <p className="analytics-summary-text">
                  Total Issues: <strong>{analyticsData.total}</strong>
                </p>
                <p className="analytics-summary-text">
                  Resolution Rate: <strong>{analyticsData.response_rate}%</strong>
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Insights Card */}
        <div className="analytics-insights-card">
          <h3 className="analytics-insights-title">📌 Key Insights</h3>
          <div className="analytics-insights-content">
            {analyticsData.total > 0 ? (
              <>
                <div className="analytics-insight-item">
                  <span className="analytics-insight-icon">🎯</span>
                  <p>
                    <strong>{analyticsData.resolved}</strong> out of <strong>{analyticsData.total}</strong> issues have been resolved
                  </p>
                </div>
                
                <div className="analytics-insight-item">
                  <span className="analytics-insight-icon">⏳</span>
                  <p>
                    <strong>{analyticsData.in_progress}</strong> issues are currently being worked on
                  </p>
                </div>
                
                <div className="analytics-insight-item">
                  <span className="analytics-insight-icon">📢</span>
                  <p>
                    <strong>{analyticsData.reported}</strong> new issues awaiting attention
                  </p>
                </div>

                {analyticsData.response_rate >= 70 && (
                  <div className="analytics-insight-item success">
                    <span className="analytics-insight-icon">🌟</span>
                    <p>
                      Excellent resolution rate! Keep up the great work!
                    </p>
                  </div>
                )}

                {analyticsData.response_rate < 30 && analyticsData.total > 5 && (
                  <div className="analytics-insight-item warning">
                    <span className="analytics-insight-icon">⚠️</span>
                    <p>
                      Resolution rate is below average. Consider prioritizing pending issues.
                    </p>
                  </div>
                )}
              </>
            ) : (
              <div className="analytics-insight-item">
                <span className="analytics-insight-icon">ℹ️</span>
                <p>No data available for the selected filter</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analytics;