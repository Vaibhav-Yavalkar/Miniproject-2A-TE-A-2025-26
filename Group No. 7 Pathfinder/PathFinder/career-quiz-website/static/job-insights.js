// Job Insights JavaScript Module
class JobInsights {
    constructor() {
        this.baseUrl = '/api';
        this.cache = new Map();
        this.cacheTimeout = 5 * 60 * 1000; // 5 minutes
    }

    async getJobInsights(jobTitle, location = 'India') {
        const cacheKey = `${jobTitle}_${location}`;
        
        // Check cache first
        if (this.cache.has(cacheKey)) {
            const cached = this.cache.get(cacheKey);
            if (Date.now() - cached.timestamp < this.cacheTimeout) {
                return cached.data;
            }
        }

        try {
            const response = await fetch(`${this.baseUrl}/job-insights/${encodeURIComponent(jobTitle)}?location=${encodeURIComponent(location)}`);
            const result = await response.json();
            
            if (result.success) {
                // Cache the result
                this.cache.set(cacheKey, {
                    data: result.data,
                    timestamp: Date.now()
                });
                return result.data;
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            console.error('Error fetching job insights:', error);
            throw error;
        }
    }

    async getMultipleJobInsights(jobTitles, location = 'India') {
        try {
            const response = await fetch(`${this.baseUrl}/job-insights/multiple`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    job_titles: jobTitles,
                    location: location
                })
            });
            
            const result = await response.json();
            
            if (result.success) {
                return result.data;
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            console.error('Error fetching multiple job insights:', error);
            throw error;
        }
    }

    async getSalaryComparison(jobTitles) {
        try {
            const response = await fetch(`${this.baseUrl}/salary-comparison`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    job_titles: jobTitles
                })
            });
            
            const result = await response.json();
            
            if (result.success) {
                return result.data;
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            console.error('Error fetching salary comparison:', error);
            throw error;
        }
    }

    renderJobInsights(insights, containerId) {
        const container = document.getElementById(containerId);
        if (!container) {
            console.error(`Container with ID ${containerId} not found`);
            return;
        }

        const html = `
            <div class="job-insights-card">
                <div class="job-insights-header">
                    <h3>💼 ${insights.job_title} - Job Insights</h3>
                    <span class="location-badge">📍 ${insights.location}</span>
                </div>
                
                <div class="insights-grid">
                    <!-- Skills Required - Featured First -->
                    <div class="insight-section skills-section featured-section">
                        <h4>🛠️ Essential Skills Required</h4>
                        <div class="skills-list">
                            ${insights.skills_in_demand.map(skill => 
                                `<span class="skill-tag priority-skill">${skill}</span>`
                            ).join('')}
                        </div>
                        <div class="skills-note">
                            <small>💡 These are the most in-demand skills for ${insights.job_title} positions</small>
                        </div>
                    </div>

                    <!-- Salary Information -->
                    <div class="insight-section salary-section">
                        <h4>💰 Salary Information</h4>
                        <div class="salary-range">
                            <div class="salary-item">
                                <span class="label">Average:</span>
                                <span class="value">₹${insights.salary_info.formatted.avg}</span>
                            </div>
                            <div class="salary-item">
                                <span class="label">Range:</span>
                                <span class="value">${insights.salary_info.formatted.range}</span>
                            </div>
                            <div class="experience-level">
                                <small>Experience: ${insights.salary_info.experience_level}</small>
                            </div>
                        </div>
                    </div>

                    <!-- Market Trends -->
                    <div class="insight-section trends-section">
                        <h4>📈 Market Trends</h4>
                        <div class="trend-info">
                            <div class="growth-rate">
                                <span class="growth-number">${insights.market_trends.growth}%</span>
                                <span class="growth-label">Expected Growth</span>
                            </div>
                            <div class="demand-level">
                                <span class="demand-badge demand-${insights.market_trends.demand.replace(' ', '-')}">
                                    ${insights.market_trends.demand.toUpperCase()} DEMAND
                                </span>
                            </div>
                            <p class="trend-description">${insights.market_trends.description}</p>
                        </div>
                    </div>

                    <!-- Job Availability -->
                    <div class="insight-section availability-section">
                        <h4>🎯 Job Availability</h4>
                        <div class="availability-stats">
                            <div class="stat-item">
                                <span class="stat-number">${insights.job_availability.total_openings}</span>
                                <span class="stat-label">Total Openings</span>
                            </div>
                            <div class="stat-item">
                                <span class="stat-number">${insights.job_availability.new_this_week}</span>
                                <span class="stat-label">New This Week</span>
                            </div>
                            ${insights.job_availability.remote_available ? 
                                '<div class="remote-badge">🏠 Remote Available</div>' : 
                                '<div class="office-badge">🏢 Office-based</div>'
                            }
                        </div>
                        <div class="top-companies">
                            <h5>Top Companies Hiring:</h5>
                            <div class="companies-list">
                                ${insights.job_availability.top_companies_hiring.map(company => 
                                    `<span class="company-tag">${company}</span>`
                                ).join('')}
                            </div>
                        </div>
                    </div>


                    <!-- Career Outlook -->
                    <div class="insight-section outlook-section">
                        <h4>🔮 Career Outlook</h4>
                        <div class="outlook-grid">
                            <div class="outlook-item">
                                <span class="outlook-label">Overall Rating:</span>
                                <span class="outlook-value rating-${insights.career_outlook.rating.toLowerCase().replace(' ', '-')}">${insights.career_outlook.rating}</span>
                            </div>
                            <div class="outlook-item">
                                <span class="outlook-label">Job Security:</span>
                                <span class="outlook-value">${insights.career_outlook.job_security}</span>
                            </div>
                            <div class="outlook-item">
                                <span class="outlook-label">Advancement:</span>
                                <span class="outlook-value">${insights.career_outlook.advancement_opportunities}</span>
                            </div>
                            <div class="outlook-item">
                                <span class="outlook-label">Work-Life Balance:</span>
                                <span class="outlook-value">${insights.career_outlook.work_life_balance}</span>
                            </div>
                        </div>
                        <p class="future-prospects">${insights.career_outlook.future_prospects}</p>
                    </div>
                </div>

                <div class="insights-footer">
                    <small>Last updated: ${new Date(insights.last_updated).toLocaleString()}</small>
                </div>
            </div>
        `;

        container.innerHTML = html;
    }

    renderSalaryComparison(comparisonData, containerId) {
        const container = document.getElementById(containerId);
        if (!container) {
            console.error(`Container with ID ${containerId} not found`);
            return;
        }

        const html = `
            <div class="salary-comparison-card">
                <h3>💰 Salary Comparison</h3>
                
                <div class="comparison-highlights">
                    <div class="highlight-item">
                        <h4>🏆 Highest Paying</h4>
                        <div class="highlight-content">
                            <span class="job-title">${comparisonData.highest_paying.job_title}</span>
                            <span class="salary-amount">₹${comparisonData.highest_paying.formatted_range}</span>
                        </div>
                    </div>
                    <div class="highlight-item">
                        <h4>🚀 Fastest Growing</h4>
                        <div class="highlight-content">
                            <span class="job-title">${comparisonData.fastest_growing.job_title}</span>
                            <span class="growth-rate">${comparisonData.fastest_growing.growth_rate}% growth</span>
                        </div>
                    </div>
                </div>

                <div class="comparison-table">
                    <table>
                        <thead>
                            <tr>
                                <th>Job Title</th>
                                <th>Salary Range</th>
                                <th>Average</th>
                                <th>Growth Rate</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${comparisonData.comparison.map(job => `
                                <tr>
                                    <td class="job-title-cell">${job.job_title}</td>
                                    <td class="salary-range-cell">${job.formatted_range}</td>
                                    <td class="avg-salary-cell">₹${this.formatSalary(job.avg_salary)}</td>
                                    <td class="growth-cell">
                                        <span class="growth-badge">${job.growth_rate}%</span>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            </div>
        `;

        container.innerHTML = html;
    }

    formatSalary(amount) {
        if (amount >= 10000000) {
            return `${(amount / 10000000).toFixed(1)} Cr`;
        } else if (amount >= 100000) {
            return `${(amount / 100000).toFixed(1)} L`;
        } else {
            return amount.toLocaleString();
        }
    }

    showLoading(containerId) {
        const container = document.getElementById(containerId);
        if (container) {
            container.innerHTML = `
                <div class="loading-container">
                    <div class="loading-spinner"></div>
                    <p>Fetching real-time job insights...</p>
                </div>
            `;
        }
    }

    showError(containerId, message) {
        const container = document.getElementById(containerId);
        if (container) {
            container.innerHTML = `
                <div class="error-container">
                    <div class="error-icon">⚠️</div>
                    <p>Error: ${message}</p>
                    <button onclick="location.reload()" class="retry-btn">Retry</button>
                </div>
            `;
        }
    }
}

// Initialize the job insights service
const jobInsights = new JobInsights();

// Export for global use
window.jobInsights = jobInsights;
