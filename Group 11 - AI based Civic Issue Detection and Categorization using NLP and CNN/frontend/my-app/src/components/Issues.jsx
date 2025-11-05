import React, { useState, useEffect } from 'react';
import { BiSolidLike } from 'react-icons/bi';
import { FaPlus } from 'react-icons/fa';
import { CiCircleRemove } from 'react-icons/ci';
import { useNavigate } from 'react-router-dom';
import '../styles/Issues.css';

const Issues = ({ refreshTrigger = 0, user }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('All Status');
  const [sortBy, setSortBy] = useState('Date Reported');
  const [likedIssues, setLikedIssues] = useState(new Set());
  const [issues, setIssues] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [likingIssues, setLikingIssues] = useState(new Set());
  const [updatingStatus, setUpdatingStatus] = useState(new Set());
  
  // Initialize navigate hook for routing
  const navigate = useNavigate();

  // Function to get category from URL query parameters
  const getCategoryFromUrl = () => {
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get('category');
  };

  // Function to get properly formatted image URL
  const getImageUrl = (imageUrl) => {
    // If no image URL or empty string, use placeholder
    if (!imageUrl || imageUrl.trim() === '' || imageUrl === '/issues/' || imageUrl === '/issues') {
      return '/issues/placeholder.jpg';
    }
    
    // If the URL already starts with /issues/, use as is
    if (imageUrl.startsWith('/issues/')) {
      return imageUrl;
    }
    
    // If it's just a filename, add /issues/ prefix
    return `/issues/${imageUrl}`;
  };

  // Function to fetch issues from API (with optional category filter)
  const fetchIssues = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // Get category from URL query parameters
      const urlParams = new URLSearchParams(window.location.search);
      const categoryParam = urlParams.get('category');
      
      // Build API URL with optional category parameter
      let apiUrl = 'http://localhost:5000/api/issues';
      if (categoryParam) {
        apiUrl += `?category=${encodeURIComponent(categoryParam)}`;
      }
      
      console.log('Fetching issues from API with URL:', apiUrl);
      const response = await fetch(apiUrl, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      console.log('Received data:', data);
      
      if (data.issues && Array.isArray(data.issues)) {
        // Transform the data to match the expected format
        const transformedIssues = data.issues.map(issue => ({
          id: issue.id,
          title: issue.title || `${issue.locality}, ${issue.zipcode}`,
          date: issue.date,
          author: issue.author,
          locality: issue.locality,
          zipcode: issue.zipcode,
          status: issue.status,
          category: issue.category || 'Uncategorized', // Add category field
          
          votes: issue.votes || 0,
          image: getImageUrl(issue.image),
          description: issue.description
        }));
        
        console.log('Transformed issues:', transformedIssues);
        setIssues(transformedIssues);
      } else {
        console.error('Invalid data format received:', data);
        setIssues([]);
      }
    } catch (err) {
      console.error('Error fetching issues:', err);
      setError('Failed to load issues. Please try again later.');
      setIssues([]);
    } finally {
      setLoading(false);
    }
  };

  // Function to like an issue via API
  const likeIssue = async (issueId) => {
    try {
      const url = `http://localhost:5000/api/issues/${issueId}/like`;
      console.log('Making like request to:', url);
      
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      console.log('Like response status:', response.status);
      
      if (!response.ok) {
        const errorText = await response.text();
        console.error('Like error response:', errorText);
        
        let errorData;
        try {
          errorData = JSON.parse(errorText);
        } catch (e) {
          throw new Error(`Server error: ${response.status} - ${errorText}`);
        }
        throw new Error(errorData.error || 'Failed to like issue');
      }

      const data = await response.json();
      console.log('Like success response:', data);
      return data.likes;
    } catch (err) {
      console.error('Error liking issue:', err);
      throw err;
    }
  };

  // Function to update issue status (Admin only)
  const updateIssueStatus = async (issueId, newStatus) => {
    try {
      const url = `http://localhost:5000/api/issues/${issueId}/status`;
      console.log('Making status update request to:', url, 'with status:', newStatus);
      
      const response = await fetch(url, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ status: newStatus })
      });

      console.log('Status update response status:', response.status);
      
      if (!response.ok) {
        const errorText = await response.text();
        console.error('Status update error response:', errorText);
        
        let errorData;
        try {
          errorData = JSON.parse(errorText);
        } catch (e) {
          throw new Error(`Server error: ${response.status} - ${errorText}`);
        }
        throw new Error(errorData.error || 'Failed to update status');
      }

      const data = await response.json();
      console.log('Status update success response:', data);
      return data.status;
    } catch (err) {
      console.error('Error updating issue status:', err);
      throw err;
    }
  };

  // Function to clear category filter
  const clearCategoryFilter = () => {
    window.history.pushState({}, '', '/issues');
    fetchIssues();
  };

  // Function to handle navigation to Report Issue form
  const handleNavigateToReport = () => {
    navigate('/dashboard/report');
  };

  // Fetch issues on component mount and when refreshTrigger changes
  useEffect(() => {
    console.log('Issues component mounted/refreshTrigger changed:', refreshTrigger);
    fetchIssues();
  }, [refreshTrigger]);

  // Add this useEffect to listen for URL changes
  useEffect(() => {
    const handleUrlChange = () => {
      console.log('URL changed, refetching issues');
      fetchIssues();
    };

    // Listen for popstate events (back/forward navigation)
    window.addEventListener('popstate', handleUrlChange);

    return () => {
      window.removeEventListener('popstate', handleUrlChange);
    };
  }, []);

  const handleLike = async (issueId) => {
    // Prevent multiple clicks on the same issue
    if (likedIssues.has(issueId) || likingIssues.has(issueId)) {
      console.log('Issue already liked or being liked:', issueId);
      return;
    }

    // Mark this issue as being liked (to prevent multiple requests)
    setLikingIssues(prev => new Set([...prev, issueId]));

    try {
      // Call API to like the issue
      const updatedLikes = await likeIssue(issueId);
      
      // Update local state with the server response
      setIssues(prevIssues => 
        prevIssues.map(issue => 
          issue.id === issueId 
            ? { ...issue, votes: updatedLikes }
            : issue
        )
      );
      
      // Mark this issue as liked by current user
      setLikedIssues(prevLiked => new Set([...prevLiked, issueId]));
      
      console.log('Issue liked successfully:', issueId, 'New likes:', updatedLikes);
    } catch (err) {
      console.error('Failed to like issue:', err);
      setError('Failed to like issue. Please try again.');
      
      // Clear error after a few seconds
      setTimeout(() => setError(null), 3000);
    } finally {
      // Remove from liking set
      setLikingIssues(prev => {
        const newSet = new Set(prev);
        newSet.delete(issueId);
        return newSet;
      });
    }
  };

  // Handle status change for admin users
  const handleStatusChange = async (issueId, newStatus) => {
    // Prevent multiple status updates on the same issue
    if (updatingStatus.has(issueId)) {
      console.log('Issue status already being updated:', issueId);
      return;
    }

    // Mark this issue as being updated
    setUpdatingStatus(prev => new Set([...prev, issueId]));

    try {
      // Call API to update the issue status
      const updatedStatus = await updateIssueStatus(issueId, newStatus);
      
      // Update local state with the server response
      setIssues(prevIssues => 
        prevIssues.map(issue => 
          issue.id === issueId 
            ? { ...issue, status: updatedStatus }
            : issue
        )
      );
      
      console.log('Issue status updated successfully:', issueId, 'New status:', updatedStatus);
    } catch (err) {
      console.error('Failed to update issue status:', err);
      setError('Failed to update status. Please try again.');
      
      // Clear error after a few seconds
      setTimeout(() => setError(null), 3000);
    } finally {
      // Remove from updating set
      setUpdatingStatus(prev => {
        const newSet = new Set(prev);
        newSet.delete(issueId);
        return newSet;
      });
    }
  };

  // Function to handle manual refresh
  const handleRefresh = () => {
    console.log('Manual refresh triggered');
    fetchIssues();
  };

  const filteredIssues = issues.filter(issue => {
    const matchesSearch = 
      (issue.title && issue.title.toLowerCase().includes(searchTerm.toLowerCase())) ||
      (issue.locality && issue.locality.toLowerCase().includes(searchTerm.toLowerCase())) ||
      (issue.description && issue.description.toLowerCase().includes(searchTerm.toLowerCase()));
    
    const matchesStatus = statusFilter === 'All Status' || issue.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  // Sort issues based on sortBy value
  const sortedIssues = [...filteredIssues].sort((a, b) => {
    switch (sortBy) {
      case 'Most Votes':
        return b.votes - a.votes;
      case 'Alphabetical':
        return (a.title || '').localeCompare(b.title || '');
      case 'Date Reported':
      default:
        return new Date(b.date) - new Date(a.date);
    }
  });

  const isAdmin = user?.role === 'admin';
  const currentCategory = getCategoryFromUrl();

  // Debug logging
  console.log('Issues component - user:', user);
  console.log('Issues component - isAdmin:', isAdmin);
  console.log('Current category from URL:', currentCategory);

  if (loading) {
    return (
      <div className="issues-container">
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>Loading issues...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="issues-container">
      {/* Header with refresh button and admin indicator */}
      <div className="issues-header">
        <div className="issues-title-section">
          <h2>Community Issues</h2>
          {currentCategory && (
            <div className="category-section">
              <div className="category-indicator">
                <span className="category-label">Category:</span>
                <span className="category-name">{currentCategory}</span>
                <button 
                  className="clear-category-btn-icon"
                  onClick={clearCategoryFilter}
                  title="Clear category filter"
                  aria-label="Clear category filter"
                >
                  <CiCircleRemove />
                </button>
              </div>
            </div>
          )}
        </div>
        <div className="header-actions">
          {isAdmin && <span className="admin-indicator">Admin View</span>}
          <button onClick={handleRefresh} className="refresh-btn" disabled={loading}>
            🔄 Refresh
          </button>
        </div>
      </div>

      {/* Error message */}
      {error && (
        <div className="error-container">
          <p className="error-message">{error}</p>
          <button onClick={handleRefresh} className="retry-btn">
            Try Again
          </button>
        </div>
      )}

      {/* Filters Section */}
      <div className="issues-filters">
        <div className="search-box">
          <input
            type="text"
            placeholder="Search by city, area, or description..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="search-input"
          />
        </div>
        
        <div className="filter-dropdowns">
          <select 
            value={statusFilter} 
            onChange={(e) => setStatusFilter(e.target.value)}
            className="filter-dropdown"
          >
            <option value="All Status">All Status</option>
            <option value="Reported">Reported</option>
            <option value="In Progress">In Progress</option>
            <option value="Resolved">Resolved</option>
          </select>
          
          <select 
            value={sortBy} 
            onChange={(e) => setSortBy(e.target.value)}
            className="filter-dropdown"
          >
            <option value="Date Reported">Date Reported</option>
            <option value="Most Votes">Most Votes</option>
            <option value="Alphabetical">Alphabetical</option>
          </select>
        </div>
      </div>

      {/* Issues Count */}
      <div className="issues-count">
        <p>
          Showing {sortedIssues.length} of {issues.length} issues
          {currentCategory && ` in "${currentCategory}"`}
        </p>
      </div>

      {/* Issues Grid */}
      <div className="issues-grid">
        {sortedIssues.length === 0 ? (
          <div className="no-issues">
            {currentCategory ? (
              <>
                <p>No issues found in the "{currentCategory}" category.</p>
                <button onClick={clearCategoryFilter} className="clear-filters-btn">
                  View All Issues
                </button>
              </>
            ) : (
              <>
                <p>No issues found matching your criteria.</p>
                {searchTerm || statusFilter !== 'All Status' ? (
                  <button onClick={() => {
                    setSearchTerm('');
                    setStatusFilter('All Status');
                  }} className="clear-filters-btn">
                    Clear Filters
                  </button>
                ) : null}
              </>
            )}
          </div>
        ) : (
          sortedIssues.map((issue) => (
            <div key={issue.id} className="issue-card">
              <div className="issue-image-container">
                <img 
                  src={issue.image} 
                  alt={`Issue at ${issue.title}`}
                  className="issue-image"
                  onError={(e) => {
                    // If image fails to load, try placeholder
                    if (e.target.src !== '/issues/placeholder.jpg') {
                      e.target.src = '/issues/placeholder.jpg';
                    } else {
                      // If even placeholder fails, hide the image
                      e.target.style.display = 'none';
                    }
                  }}
                />
                {/* Status Badge or Admin Status Dropdown */}
                {isAdmin ? (
                  <div className="admin-status-control">
                    <select
                      value={issue.status}
                      onChange={(e) => handleStatusChange(issue.id, e.target.value)}
                      disabled={updatingStatus.has(issue.id)}
                      className={`admin-status-dropdown status-${issue.status.toLowerCase().replace(/\s+/g, '-')} ${updatingStatus.has(issue.id) ? 'updating' : ''}`}
                    >
                      <option value="Reported">Reported</option>
                      <option value="In Progress">In Progress</option>
                      <option value="Resolved">Resolved</option>
                    </select>
                    {updatingStatus.has(issue.id) && (
                      <div className="status-loading">⟳</div>
                    )}
                  </div>
                ) : (
                  <div 
                    className="issue-status-badge" 
                    data-status={issue.status.toLowerCase().replace(/\s+/g, '-')}
                  >
                    {issue.status}
                  </div>
                )}
                <div className="issue-icons">
                  <span className="issue-icon">📷</span>
                  {issue.votes > 0 && <span className="issue-icon">👥</span>}
                </div>
              </div>
              
              <div className="issue-content">
                <h3 className="issue-title">{issue.title}</h3>
                
              
                {issue.description && (
                  <p className="issue-description">
                    {issue.description.length > 100 
                      ? `${issue.description.substring(0, 100)}...` 
                      : issue.description}
                  </p>
                )}
                
                <div className="issue-meta">
                  <span className="issue-author">👤 {issue.author}</span>
                  <span className="issue-locality">📍 {issue.locality}</span>
                </div>
                
                <div className="issue-date-section">
                  <span className="issue-date">📅 {issue.date}</span>
                </div>
                
                <div className="issue-actions">
                  <div className="issue-votes">
                    <span className="vote-count">{issue.votes}</span>
                    <button 
                      className={`vote-btn ${likedIssues.has(issue.id) ? 'liked' : ''} ${likingIssues.has(issue.id) ? 'liking' : ''}`}
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        handleLike(issue.id);
                      }}
                      disabled={likedIssues.has(issue.id) || likingIssues.has(issue.id)}
                      title={
                        likedIssues.has(issue.id) 
                          ? 'Already liked' 
                          : likingIssues.has(issue.id)
                          ? 'Liking...'
                          : 'Like this issue'
                      }
                    >
                      <BiSolidLike />
                      {likingIssues.has(issue.id) && <span className="loading-dots">...</span>}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Floating Action Button */}
      <button 
        className="floating-action-btn"
        onClick={handleNavigateToReport}
        title="Report New Issue"
        aria-label="Report New Issue"
      >
        <FaPlus />
      </button>
    </div>
  );
};

export default Issues;