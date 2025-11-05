import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { BiSolidLike } from 'react-icons/bi';
import { MdLocationPin } from 'react-icons/md';
import { HiPencil } from 'react-icons/hi2';
import Issues from './Issues.jsx';
import '../styles/Main.css';
import Analytics from './Analytics.jsx';

// Report Issue Form Component
const ReportIssueForm = ({ user, onClose, onIssueReported }) => {
  const [formData, setFormData] = useState({
    description: '',
    locality: '',
    zipcode: user?.zipcode || '',
    image: null
  });
  const [errors, setErrors] = useState({});
  const [imagePreview, setImagePreview] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isGettingLocation, setIsGettingLocation] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) {
        setErrors(prev => ({
          ...prev,
          image: 'Image size should be less than 5MB'
        }));
        return;
      }
      setFormData(prev => ({
        ...prev,
        image: file
      }));
      
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
      
      if (errors.image) {
        setErrors(prev => ({
          ...prev,
          image: ''
        }));
      }
    }
  };

  const removeImage = () => {
    setFormData(prev => ({
      ...prev,
      image: null
    }));
    setImagePreview(null);
    const fileInput = document.getElementById('image-upload');
    if (fileInput) {
      fileInput.value = '';
    }
  };

  const handleUseLocation = () => {
    if (!navigator.geolocation) {
      setErrors(prev => ({
        ...prev,
        locality: 'Geolocation is not supported by this browser'
      }));
      return;
    }

    setIsGettingLocation(true);
    setErrors(prev => ({
      ...prev,
      locality: ''
    }));

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const { latitude, longitude } = position.coords;
        
        try {
          const response = await fetch(
            `http://localhost:5000/api/reverse_geocode?lat=${latitude}&lng=${longitude}`,
            {
              method: 'GET',
              headers: {
                'Content-Type': 'application/json',
              },
            }
          );

          const data = await response.json();

          if (response.ok) {
            let finalLocalityText = '';
            
            if (data.address && data.full_address) {
              const fullAddressParts = data.full_address.split(',').map(part => part.trim());
              const backendLocality = data.address;
              
              const cityKeywords = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad', 'Pune', 'Ahmedabad', 'Surat', 'Jaipur'];
              let detectedCity = '';
              
              for (const part of fullAddressParts) {
                if (cityKeywords.some(city => part.toLowerCase().includes(city.toLowerCase()))) {
                  detectedCity = part;
                  break;
                }
                if (part.length > 3 && !/\d/.test(part) && !part.toLowerCase().includes('road') && !part.toLowerCase().includes('street')) {
                  const partIndex = fullAddressParts.indexOf(part);
                  if (partIndex > 0) {
                    detectedCity = part;
                    break;
                  }
                }
              }
              
              if (detectedCity && !backendLocality.toLowerCase().includes(detectedCity.toLowerCase())) {
                finalLocalityText = `${backendLocality}, ${detectedCity}`;
              } else {
                finalLocalityText = backendLocality;
              }
            }
            
            if (!finalLocalityText && data.full_address) {
              const addressParts = data.full_address.split(',').map(part => part.trim());
              
              let locality = '';
              let city = '';
              
              if (addressParts[0]) {
                locality = addressParts[0];
              }
              
              for (let i = 1; i < Math.min(addressParts.length, 4); i++) {
                const part = addressParts[i];
                if (part && part.length > 2 && !/^\d/.test(part) && 
                    !part.toLowerCase().includes('road') && 
                    !part.toLowerCase().includes('street') &&
                    !part.toLowerCase().includes('pin') &&
                    !part.toLowerCase().includes('post')) {
                  city = part;
                  break;
                }
              }
              
              if (locality && city && !locality.toLowerCase().includes(city.toLowerCase())) {
                finalLocalityText = `${locality}, ${city}`;
              } else {
                finalLocalityText = locality || data.address || 'Unknown Location';
              }
            }
            
            if (!finalLocalityText) {
              finalLocalityText = data.address || 'Unknown Location';
            }
            
            setFormData(prev => ({
              ...prev,
              locality: finalLocalityText
            }));
          } else {
            setErrors(prev => ({
              ...prev,
              locality: data.error || 'Failed to get location address'
            }));
          }
        } catch (error) {
          console.error('Error fetching location:', error);
          setErrors(prev => ({
            ...prev,
            locality: 'Failed to connect to location service'
          }));
        } finally {
          setIsGettingLocation(false);
        }
      },
      (error) => {
        setIsGettingLocation(false);
        let errorMessage = 'Unable to get your location';
        
        switch (error.code) {
          case error.PERMISSION_DENIED:
            errorMessage = 'Location access denied. Please allow location access and try again.';
            break;
          case error.POSITION_UNAVAILABLE:
            errorMessage = 'Location information is unavailable.';
            break;
          case error.TIMEOUT:
            errorMessage = 'Location request timed out.';
            break;
          default:
            errorMessage = 'Unable to get your location';
        }
        
        setErrors(prev => ({
          ...prev,
          locality: errorMessage
        }));
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 60000
      }
    );
  };

  const getWordCount = (text) => {
    return text.trim() ? text.trim().split(/\s+/).length : 0;
  };

  const validateForm = () => {
    const newErrors = {};
    
    // UPDATED VALIDATION: Either description or image must be provided
    const hasDescription = formData.description.trim().length > 0;
    const hasImage = formData.image !== null;
    
    if (!hasDescription && !hasImage) {
      newErrors.description = 'Please provide either a description or an image';
      newErrors.image = 'Please provide either a description or an image';
    } else if (hasDescription) {
      // Only validate description if it's provided
      if (formData.description.length < 10) {
        newErrors.description = 'Description must be at least 10 characters';
      } else {
        const wordCount = getWordCount(formData.description);
        if (wordCount > 150) {
          newErrors.description = 'Description must not exceed 150 words';
        }
      }
    }
    
    if (!formData.locality.trim()) {
      newErrors.locality = 'Locality is required';
    }
    
    if (!formData.zipcode.trim()) {
      newErrors.zipcode = 'ZIP code is required';
    } else if (!/^\d{5,6}$/.test(formData.zipcode)) {
      newErrors.zipcode = 'ZIP code must be 5-6 digits';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setIsSubmitting(true);

    try {
      const submitData = new FormData();
      submitData.append('description', formData.description);
      submitData.append('locality', formData.locality);
      submitData.append('zipcode', formData.zipcode);
      submitData.append('reported_by', user?.username || 'Anonymous');
      
      if (formData.image) {
        submitData.append('image', formData.image);
      }

      const response = await fetch('http://localhost:5000/api/report_issue', {
        method: 'POST',
        body: submitData,
      });

      const result = await response.json();

      if (response.ok) {
        alert('Issue reported successfully!');
        
        setFormData({
          description: '',
          locality: '',
          zipcode: user?.zipcode || '',
          image: null
        });
        setImagePreview(null);
        setErrors({});
        
        if (onIssueReported) {
          onIssueReported();
        }
        
        onClose();
      } else {
        alert(`Error: ${result.error || 'Failed to submit report'}`);
      }
    } catch (error) {
      console.error('Error submitting report:', error);
      alert('Failed to submit report. Please check your connection and try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const currentWordCount = getWordCount(formData.description);

  return (
    <form className="report-issue-form" onSubmit={handleSubmit}>
      <div className="form-group">
        <label className="form-label">Description (Max 150 words) - Optional if image provided</label>
        <textarea
          name="description"
          value={formData.description}
          onChange={handleChange}
          className={`form-textarea ${errors.description ? 'error' : ''}`}
          placeholder="Describe the issue in detail..."
          rows="6"
          disabled={isSubmitting}
        />
        <div className={`word-count ${currentWordCount > 150 ? 'over-limit' : ''}`}>
          {currentWordCount} / 150 words
        </div>
        {errors.description && <span className="error-message">{errors.description}</span>}
      </div>

      <div className="form-row">
        <div className="form-group half">
          <label className="form-label">Locality *</label>
          <div className="locality-input-container">
            <input
              type="text"
              name="locality"
              value={formData.locality}
              onChange={handleChange}
              className={`form-input ${errors.locality ? 'error' : ''}`}
              placeholder="Area/Neighborhood"
              disabled={isSubmitting}
            />
            <button
              type="button"
              className={`use-location-btn ${isGettingLocation ? 'loading' : ''}`}
              onClick={handleUseLocation}
              disabled={isSubmitting || isGettingLocation}
              title={isGettingLocation ? 'Getting location...' : 'Use my current location'}
            >
              <MdLocationPin />
              {isGettingLocation && <span className="loading-dots">...</span>}
            </button>
          </div>
          {errors.locality && <span className="error-message">{errors.locality}</span>}
        </div>

        <div className="form-group half">
          <label className="form-label">ZIP Code *</label>
          <input
            type="text"
            name="zipcode"
            value={formData.zipcode}
            onChange={handleChange}
            className={`form-input ${errors.zipcode ? 'error' : ''}`}
            placeholder="ZIP Code"
            disabled={isSubmitting}
          />
          {errors.zipcode && <span className="error-message">{errors.zipcode}</span>}
        </div>
      </div>

      <div className="form-group">
        <label className="form-label">Upload Image - Optional if description provided</label>
        <div className="image-upload-container">
          <input
            type="file"
            id="image-upload"
            accept="image/*"
            onChange={handleImageChange}
            className="image-input"
            disabled={isSubmitting}
          />
          <label htmlFor="image-upload" className={`image-upload-btn ${isSubmitting ? 'disabled' : ''}`}>
            <span className="upload-icon">📷</span>
            Choose Image
          </label>
          <span className="upload-hint">Max size: 5MB</span>
        </div>
        {errors.image && <span className="error-message">{errors.image}</span>}
        
        {imagePreview && (
          <div className="image-preview">
            <img src={imagePreview} alt="Preview" className="preview-img" />
            <button 
              type="button" 
              className="remove-image-btn" 
              onClick={removeImage}
              disabled={isSubmitting}
            >
              <span>✕</span>
            </button>
          </div>
        )}
      </div>

      <div className="form-actions">
        <button 
          type="button" 
          className="cancel-btn" 
          onClick={onClose}
          disabled={isSubmitting}
        >
          Cancel
        </button>
        <button 
          type="submit" 
          className="submit-btn"
          disabled={isSubmitting}
        >
          {isSubmitting ? 'Submitting...' : 'Submit Report'}
        </button>
      </div>
    </form>
  );
};

// My Posts Component
const MyPosts = ({ user, onIssueReported }) => {
  const [myIssues, setMyIssues] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [likedIssues, setLikedIssues] = useState(new Set());
  const [likingIssues, setLikingIssues] = useState(new Set());
  const [deletingIssues, setDeletingIssues] = useState(new Set());

  const getImageUrl = (imageUrl) => {
    if (!imageUrl || imageUrl.trim() === '' || imageUrl === '/issues/' || imageUrl === '/issues') {
      return '/issues/placeholder.jpg';
    }
    
    if (imageUrl.startsWith('/issues/')) {
      return imageUrl;
    }
    
    return `/issues/${imageUrl}`;
  };

  const fetchMyIssues = async () => {
    if (!user?.username) {
      setError('User not found');
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`http://localhost:5000/api/my_issues/${user.username}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      if (data.issues && Array.isArray(data.issues)) {
        const transformedIssues = data.issues.map(issue => ({
          id: issue.id,
          title: issue.title || `${issue.locality}, ${issue.zipcode}`,
          date: issue.date,
          author: issue.author,
          locality: issue.locality,
          zipcode: issue.zipcode,
          status: issue.status,
          category: issue.category || 'Uncategorized',
          votes: issue.votes || 0,
          image: getImageUrl(issue.image),
          description: issue.description,
          tags: issue.tags || []
        }));
        
        setMyIssues(transformedIssues);
      } else {
        setMyIssues([]);
      }
    } catch (err) {
      console.error('Error fetching my issues:', err);
      setError('Failed to load your posts. Please try again later.');
      setMyIssues([]);
    } finally {
      setLoading(false);
    }
  };

  const likeIssue = async (issueId) => {
    try {
      const url = `http://localhost:5000/api/issues/${issueId}/like`;
      
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        const errorText = await response.text();
        let errorData;
        try {
          errorData = JSON.parse(errorText);
        } catch (e) {
          throw new Error(`Server error: ${response.status} - ${errorText}`);
        }
        throw new Error(errorData.error || 'Failed to like issue');
      }

      const data = await response.json();
      return data.likes;
    } catch (err) {
      console.error('Error liking issue:', err);
      throw err;
    }
  };

  const deleteIssue = async (issueId) => {
    try {
      const url = `http://localhost:5000/api/issues/${issueId}`;
      
      const response = await fetch(url, {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        const errorText = await response.text();
        let errorData;
        try {
          errorData = JSON.parse(errorText);
        } catch (e) {
          throw new Error(`Server error: ${response.status} - ${errorText}`);
        }
        throw new Error(errorData.error || 'Failed to delete issue');
      }

      const data = await response.json();
      return data;
    } catch (err) {
      console.error('Error deleting issue:', err);
      throw err;
    }
  };

  const handleLike = async (issueId) => {
    if (likedIssues.has(issueId) || likingIssues.has(issueId)) {
      return;
    }

    setLikingIssues(prev => new Set([...prev, issueId]));

    try {
      const updatedLikes = await likeIssue(issueId);
      
      setMyIssues(prevIssues => 
        prevIssues.map(issue => 
          issue.id === issueId 
            ? { ...issue, votes: updatedLikes }
            : issue
        )
      );
      
      setLikedIssues(prevLiked => new Set([...prevLiked, issueId]));
    } catch (err) {
      setError('Failed to like issue. Please try again.');
      setTimeout(() => setError(null), 3000);
    } finally {
      setLikingIssues(prev => {
        const newSet = new Set(prev);
        newSet.delete(issueId);
        return newSet;
      });
    }
  };

  const handleDelete = async (issueId, issueTitle) => {
    const confirmMessage = `Are you sure you want to delete the issue "${issueTitle}"?\n\nThis action cannot be undone.`;
    if (!window.confirm(confirmMessage)) {
      return;
    }

    if (deletingIssues.has(issueId)) {
      return;
    }

    setDeletingIssues(prev => new Set([...prev, issueId]));

    try {
      await deleteIssue(issueId);
      
      setMyIssues(prevIssues => 
        prevIssues.filter(issue => issue.id !== issueId)
      );
      
      setLikedIssues(prevLiked => {
        const newSet = new Set(prevLiked);
        newSet.delete(issueId);
        return newSet;
      });
    } catch (err) {
      setError(`Failed to delete issue: ${err.message}`);
      setTimeout(() => setError(null), 5000);
    } finally {
      setDeletingIssues(prev => {
        const newSet = new Set(prev);
        newSet.delete(issueId);
        return newSet;
      });
    }
  };

  const handleRefresh = () => {
    fetchMyIssues();
  };

  useEffect(() => {
    fetchMyIssues();
  }, [user?.username, onIssueReported]);

  if (loading) {
    return (
      <div className="content-section">
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>Loading your posts...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="content-section">
      <div className="my-posts-header">
        <h2>My Posts</h2>
        <button onClick={handleRefresh} className="refresh-btn" disabled={loading}>
          🔄 Refresh
        </button>
      </div>

      {error && (
        <div className="error-container">
          <p className="error-message">{error}</p>
          <button onClick={handleRefresh} className="retry-btn">
            Try Again
          </button>
        </div>
      )}

      <div className="my-posts-count">
        <p>You have {myIssues.length} post{myIssues.length !== 1 ? 's' : ''}</p>
      </div>

      <div className="issues-grid">
        {myIssues.length === 0 ? (
          <div className="no-issues">
            <p>You haven't reported any issues yet.</p>
            <p>Start by reporting an issue from the dashboard or using the Report Issue button.</p>
          </div>
        ) : (
          myIssues.map((issue) => (
            <div key={issue.id} className="issue-card">
              <div className="issue-image-container">
                <img 
                  src={issue.image} 
                  alt={`Issue at ${issue.title}`}
                  className="issue-image"
                  onError={(e) => {
                    if (e.target.src !== '/issues/placeholder.jpg') {
                      e.target.src = '/issues/placeholder.jpg';
                    } else {
                      e.target.style.display = 'none';
                    }
                  }}
                />
                <div 
                  className="issue-status-badge" 
                  data-status={issue.status.toLowerCase().replace(/\s+/g, '-')}
                >
                  {issue.status}
                </div>
                <div className="issue-icons">
                  <span className="issue-icon">📷</span>
                  {issue.votes > 0 && <span className="issue-icon">👥</span>}
                </div>
              </div>
              
              <div className="issue-content">
                <h3 className="issue-title">{issue.title}</h3>
                
                {issue.category && issue.category !== 'Uncategorized' && (
                  <div className="issue-category">
                    <span className="category-badge">{issue.category}</span>
                  </div>
                )}
                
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
                  
                  <div className="issue-actions-right">
                    <button className="view-details-btn">View Details</button>
                    <button 
                      className={`delete-btn ${deletingIssues.has(issue.id) ? 'deleting' : ''}`}
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        handleDelete(issue.id, issue.title);
                      }}
                      disabled={deletingIssues.has(issue.id)}
                      title={deletingIssues.has(issue.id) ? 'Deleting...' : 'Delete this issue'}
                    >
                      {deletingIssues.has(issue.id) ? (
                        <>
                          🗑️
                          <span className="loading-dots">...</span>
                        </>
                      ) : (
                        '🗑️'
                      )}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

const Main = ({ user, onLogout }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [activeSection, setActiveSection] = useState('dashboard');
  const [showReportForm, setShowReportForm] = useState(false);
  const [activeNavTab, setActiveNavTab] = useState('home');
  const [issuesRefreshTrigger, setIssuesRefreshTrigger] = useState(0);
  
  // Profile editing state
  const [isEditingProfile, setIsEditingProfile] = useState(false);
  const [profileData, setProfileData] = useState({
    email: user?.email || '',
    username: user?.username || '',
    city: user?.city || '',
    address: user?.address || '',
    zipcode: user?.zipcode || ''
  });
  const [profileErrors, setProfileErrors] = useState({});
  const [profileMessage, setProfileMessage] = useState({ type: '', text: '' });
  const [isUpdatingProfile, setIsUpdatingProfile] = useState(false);
  
  const [stats, setStats] = useState({
    reported: 0,
    in_progress: 0,
    resolved: 0,
    response_rate: 0,
    total: 0
  });
  const [statsLoading, setStatsLoading] = useState(true);
  const [statsError, setStatsError] = useState(null);

  const fetchStats = async () => {
    try {
      setStatsLoading(true);
      setStatsError(null);
      
      const response = await fetch('http://localhost:5000/api/issues/summary', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      const data = await response.json();

      if (response.ok) {
        setStats({
          reported: data.reported || 0,
          in_progress: data.in_progress || 0,
          resolved: data.resolved || 0,
          response_rate: data.response_rate || 0,
          total: data.total || 0
        });
      } else {
        setStats({
          reported: data.reported || 0,
          in_progress: data.in_progress || 0,
          resolved: data.resolved || 0,
          response_rate: data.response_rate || 0,
          total: data.total || 0
        });
        setStatsError('Unable to fetch latest statistics');
      }
    } catch (err) {
      console.error('Error fetching stats:', err);
      setStatsError('Failed to load statistics');
    } finally {
      setStatsLoading(false);
    }
  };

  useEffect(() => {
  const pathname = location.pathname;
  
  if (pathname.includes('/dashboard/issues')) {
    setActiveSection('issues');
    setActiveNavTab('issues');
  } else if (pathname.includes('/dashboard/categories')) {
    setActiveSection('categories');
    setActiveNavTab('home');
  } else if (pathname.includes('/dashboard/myposts')) {
    setActiveSection('myposts');
    setActiveNavTab('home');
  } else if (pathname.includes('/dashboard/profile')) {
    setActiveSection('profile');
    setActiveNavTab('home');
  } else if (pathname.includes('/dashboard/analytics')) {
    setActiveSection('analytics');
    setActiveNavTab('home');
  } else if (pathname.includes('/dashboard/report')) {
    setActiveSection('report');
    setShowReportForm(true);
    setActiveNavTab('home');
  } else {
    setActiveSection('dashboard');
    setActiveNavTab('home');
    setShowReportForm(false);
  }
}, [location]);

  useEffect(() => {
    fetchStats();
  }, []);

  useEffect(() => {
    if (issuesRefreshTrigger > 0) {
      fetchStats();
    }
  }, [issuesRefreshTrigger]);

  // Reset profile form when user changes
  useEffect(() => {
    setProfileData({
      email: user?.email || '',
      username: user?.username || '',
      city: user?.city || '',
      address: user?.address || '',
      zipcode: user?.zipcode || ''
    });
    setIsEditingProfile(false);
    setProfileErrors({});
    setProfileMessage({ type: '', text: '' });
  }, [user]);

  const handleProfileChange = (e) => {
    const { name, value } = e.target;
    setProfileData(prev => ({
      ...prev,
      [name]: value
    }));
    if (profileErrors[name]) {
      setProfileErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateProfileForm = () => {
    const newErrors = {};
    
    if (!profileData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(profileData.email)) {
      newErrors.email = 'Invalid email format';
    }
    
    if (!profileData.username.trim()) {
      newErrors.username = 'Username is required';
    } else if (profileData.username.trim().length < 3) {
      newErrors.username = 'Username must be at least 3 characters';
    }
    
    if (profileData.zipcode.trim() && !/^\d{5,6}$/.test(profileData.zipcode.trim())) {
      newErrors.zipcode = 'ZIP code must be 5-6 digits';
    }
    
    setProfileErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSaveProfile = async () => {
    if (!validateProfileForm()) {
      return;
    }

    setIsUpdatingProfile(true);
    setProfileMessage({ type: '', text: '' });

    try {
      const response = await fetch(`http://localhost:5000/api/update_profile/${user.username}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(profileData),
      });

      const result = await response.json();

      if (response.ok) {
        setProfileMessage({ type: 'success', text: '✅ Profile updated successfully' });
        setIsEditingProfile(false);
        
        // Update local user object if needed
        if (result.user) {
          // You may need to update the user in parent component
          console.log('Updated user:', result.user);
        }
        
        setTimeout(() => {
          setProfileMessage({ type: '', text: '' });
        }, 5000);
      } else {
        setProfileMessage({ type: 'error', text: `❌ ${result.error || 'Failed to update profile. Please try again.'}` });
      }
    } catch (error) {
      console.error('Error updating profile:', error);
      setProfileMessage({ type: 'error', text: '❌ Failed to update profile. Please try again.' });
    } finally {
      setIsUpdatingProfile(false);
    }
  };

  const handleCancelEdit = () => {
    setProfileData({
      email: user?.email || '',
      username: user?.username || '',
      city: user?.city || '',
      address: user?.address || '',
      zipcode: user?.zipcode || ''
    });
    setIsEditingProfile(false);
    setProfileErrors({});
    setProfileMessage({ type: '', text: '' });
  };

  const toggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  const toggleSidebarCollapse = () => {
    setSidebarCollapsed(!sidebarCollapsed);
  };

  const handleSectionChange = (section) => {
  setShowReportForm(false);
  setSidebarOpen(false);
  
  switch(section) {
    case 'dashboard':
      navigate('/dashboard/home');
      break;
    case 'categories':
      navigate('/dashboard/categories');
      break;
    case 'myposts':
      navigate('/dashboard/myposts');
      break;
    case 'profile':
      navigate('/dashboard/profile');
      break;
    case 'analytics':
      navigate('/dashboard/analytics');
      break;
    default:
      navigate('/dashboard/home');
  }
};

  const handleReportIssue = () => {
    navigate('/dashboard/report');
  };

  const handleCloseReportForm = () => {
    setShowReportForm(false);
    navigate('/dashboard/home');
  };

  const handleNavTabChange = (tab) => {
    setShowReportForm(false);
    
    if (tab === 'issues') {
      navigate('/dashboard/issues');
    } else {
      navigate('/dashboard/home');
    }
  };

  const handleIssueReported = () => {
    setIssuesRefreshTrigger(prev => prev + 1);
    fetchStats();
  };

  const menuItems = [
  { id: 'dashboard', label: 'Dashboard', icon: '🏠' },
  { id: 'categories', label: 'Categories', icon: '📂' },
  { id: 'myposts', label: 'My Posts', icon: '📝' },
  { id: 'profile', label: 'Profile', icon: '👤' },
  // Add Analytics option for admin users only
  ...(user?.role === 'admin' ? [{ id: 'analytics', label: 'Analytics', icon: '📊' }] : [])
];

  const renderContent = () => {
  if (activeSection === 'issues') {
    return <Issues refreshTrigger={issuesRefreshTrigger} user={user} />;
  }

  switch(activeSection) {
    case 'dashboard':
      return (
        <>
          <div className="hero-section">
            <div className="hero-content">
              <h2 className="hero-title">Welcome to CivicVoice Dashboard</h2>
              <p className="hero-description">
                Your platform to engage with local government, report issues, and make your community better.
              </p>
              <div className="hero-actions">
                <button className="cta-btn primary" onClick={handleReportIssue}>Report an Issue</button>
              </div>
            </div>
          </div>

          <section className="features-section">
            <div className="container">
              <h3 className="section-title">What you can do</h3>
              <div className="features-grid">
                <div className="feature-card">
                  <div className="feature-icon">🗳️</div>
                  <h4 className="feature-title">Report Infrastructure Issues</h4>
                  <p className="feature-description">
                    Report potholes, broken streetlights, and other infrastructure problems in your area.
                  </p>
                </div>
                <div className="feature-card">
                  <div className="feature-icon">👥</div>
                  <h4 className="feature-title">Community Engagement</h4>
                  <p className="feature-description">
                    Connect with neighbors and work together on community improvement projects.
                  </p>
                </div>
                <div className="feature-card">
                  <div className="feature-icon">📊</div>
                  <h4 className="feature-title">Track Progress</h4>
                  <p className="feature-description">
                    Monitor the status of reported issues and see government response times.
                  </p>
                </div>
              </div>
            </div>
          </section>

          <section className="stats-section">
            <div className="container">
              {statsError && (
                <div className="stats-error">
                  <p>{statsError}</p>
                  <button onClick={fetchStats} className="retry-stats-btn">
                    🔄 Retry
                  </button>
                </div>
              )}
              <div className="stats-grid">
                <div className="stat-item">
                  <div className="stat-number">
                    {statsLoading ? '...' : stats.in_progress}
                  </div>
                  <div className="stat-label">Issues In Progress</div>
                </div>
                <div className="stat-item">
                  <div className="stat-number">
                    {statsLoading ? '...' : stats.resolved}
                  </div>
                  <div className="stat-label">Issues Resolved</div>
                </div>
                <div className="stat-item">
                  <div className="stat-number">
                    {statsLoading ? '...' : `${stats.response_rate}%`}
                  </div>
                  <div className="stat-label">Response Rate</div>
                </div>
              </div>
              {!statsLoading && (
                <div className="stats-footer">
                  <p className="stats-total">Total Issues: {stats.total}</p>
                  <button onClick={fetchStats} className="refresh-stats-btn">
                    🔄 Refresh Statistics
                  </button>
                </div>
              )}
            </div>
          </section>
        </>
      );
      
    case 'report':
      return (
        <div className="content-section">
          <div className="report-form-container">
            <div className="report-form-header">
              <h2>Report an Issue</h2>
            </div>
            <ReportIssueForm 
              user={user} 
              onClose={handleCloseReportForm} 
              onIssueReported={handleIssueReported}
            />
          </div>
        </div>
      );
      
    case 'categories':
      return (
        <div className="content-section">
          <h2>Issue Categories</h2>
          <p className="categories-description">
            Select a category to explore related issues in your community
          </p>
          <div className="categories-grid">
            <button 
              className="category-card interactive"
              onClick={() => {
                navigate('/dashboard/issues?category=' + encodeURIComponent('Infrastructure & Utilities'));
              }}
            >
              <div className="category-icon">🏗️</div>
              <h3>Infrastructure & Utilities</h3>
              <p>Roads, bridges, water supply, electricity, public transport</p>
              <div className="category-arrow">→</div>
            </button>
            
            <button 
              className="category-card interactive"
              onClick={() => {
                navigate('/dashboard/issues?category=' + encodeURIComponent('Sanitation & Waste Management'));
              }}
            >
              <div className="category-icon">🗑️</div>
              <h3>Sanitation & Waste Management</h3>
              <p>Garbage collection, sewage systems, cleanliness, waste disposal</p>
              <div className="category-arrow">→</div>
            </button>
            
            <button 
              className="category-card interactive"
              onClick={() => {
                navigate('/dashboard/issues?category=' + encodeURIComponent('Public Health & Hygiene'));
              }}
            >
              <div className="category-icon">🏥</div>
              <h3>Public Health & Hygiene</h3>
              <p>Stagnant water, stray animals, public cleanliness, disease prevention</p>
              <div className="category-arrow">→</div>
            </button>
          </div>
        </div>
      );
      
    case 'myposts':
      return <MyPosts user={user} onIssueReported={issuesRefreshTrigger} />;
      
    case 'analytics':
      return <Analytics user={user} />;
      
    case 'profile':
      return (
        <div className="content-section">
          {profileMessage.text && (
            <div className={`profile-message ${profileMessage.type}`}>
              {profileMessage.text}
            </div>
          )}

          {/* Profile Header Card with Avatar */}
          <div className="profile-header-card">
            <div className="profile-avatar-circle">
              <span className="profile-avatar-icon">👤</span>
            </div>
            <div className="profile-header-info">
              <h2 className="profile-name">{user?.name || 'User Name'}</h2>
              <p className="profile-role-text">
                <span className="profile-role-highlight">{user?.role === 'admin' ? 'Administrator' : 'Community Member'}</span>
                {user?.city && <span className="profile-separator">|</span>}
                {user?.city && <span className="profile-location">{user.city}</span>}
              </p>
            </div>
          </div>

          {/* Personal Information Card */}
          <div className="profile-info-card">
            <div className="profile-card-header">
              <h3>Personal information</h3>
              {!isEditingProfile && (
                <button 
                  className="edit-profile-icon-btn"
                  onClick={() => setIsEditingProfile(true)}
                  title="Edit Profile"
                >
                  <HiPencil />
                </button>
              )}
            </div>

            {!isEditingProfile ? (
              <div className="profile-info-grid">
                <div className="profile-info-row">
                  <div className="profile-info-item">
                    <label className="profile-info-label">Name</label>
                    <p className="profile-info-value">{user?.name || 'N/A'}</p>
                  </div>
                  <div className="profile-info-item">
                    <label className="profile-info-label">Role</label>
                    <p className="profile-info-value">{user?.role || 'user'}</p>
                  </div>
                </div>

                <div className="profile-info-row">
                  <div className="profile-info-item">
                    <label className="profile-info-label">Email</label>
                    <p className="profile-info-value">{user?.email || 'N/A'}</p>
                  </div>
                  <div className="profile-info-item">
                    <label className="profile-info-label">Username</label>
                    <p className="profile-info-value">{user?.username || 'N/A'}</p>
                  </div>
                </div>

                <div className="profile-info-row">
                  <div className="profile-info-item">
                    <label className="profile-info-label">City</label>
                    <p className="profile-info-value">{user?.city || 'N/A'}</p>
                  </div>
                  <div className="profile-info-item">
                    <label className="profile-info-label">ZIP Code</label>
                    <p className="profile-info-value">{user?.zipcode || 'N/A'}</p>
                  </div>
                </div>

                <div className="profile-info-row">
                  <div className="profile-info-item profile-info-full">
                    <label className="profile-info-label">Address</label>
                    <p className="profile-info-value">{user?.address || 'N/A'}</p>
                  </div>
                </div>

                <div className="profile-info-row">
                  <div className="profile-info-item profile-info-full">
                    <label className="profile-info-label">Member since</label>
                    <p className="profile-info-value">2024</p>
                  </div>
                </div>
              </div>
            ) : (
              <div className="profile-edit-form">
                <div className="profile-form-row">
                  <div className="profile-form-group">
                    <label className="profile-form-label">Name</label>
                    <input
                      type="text"
                      className="profile-form-input disabled"
                      value={user?.name || ''}
                      disabled
                    />
                    <span className="profile-field-hint">Cannot be changed</span>
                  </div>
                  <div className="profile-form-group">
                    <label className="profile-form-label">Role</label>
                    <input
                      type="text"
                      className="profile-form-input disabled"
                      value={user?.role || 'user'}
                      disabled
                    />
                    <span className="profile-field-hint">Cannot be changed</span>
                  </div>
                </div>

                <div className="profile-form-row">
                  <div className="profile-form-group">
                    <label className="profile-form-label">Email *</label>
                    <input
                      type="email"
                      name="email"
                      className={`profile-form-input ${profileErrors.email ? 'error' : ''}`}
                      value={profileData.email}
                      onChange={handleProfileChange}
                      disabled={isUpdatingProfile}
                    />
                    {profileErrors.email && <span className="profile-error-message">{profileErrors.email}</span>}
                  </div>
                  <div className="profile-form-group">
                    <label className="profile-form-label">Username *</label>
                    <input
                      type="text"
                      name="username"
                      className={`profile-form-input ${profileErrors.username ? 'error' : ''}`}
                      value={profileData.username}
                      onChange={handleProfileChange}
                      disabled={isUpdatingProfile}
                    />
                    {profileErrors.username && <span className="profile-error-message">{profileErrors.username}</span>}
                  </div>
                </div>

                <div className="profile-form-row">
                  <div className="profile-form-group">
                    <label className="profile-form-label">City</label>
                    <input
                      type="text"
                      name="city"
                      className="profile-form-input"
                      value={profileData.city}
                      onChange={handleProfileChange}
                      disabled={isUpdatingProfile}
                      placeholder="Enter your city"
                    />
                  </div>
                  <div className="profile-form-group">
                    <label className="profile-form-label">ZIP Code</label>
                    <input
                      type="text"
                      name="zipcode"
                      className={`profile-form-input ${profileErrors.zipcode ? 'error' : ''}`}
                      value={profileData.zipcode}
                      onChange={handleProfileChange}
                      disabled={isUpdatingProfile}
                      placeholder="Enter ZIP code"
                    />
                    {profileErrors.zipcode && <span className="profile-error-message">{profileErrors.zipcode}</span>}
                  </div>
                </div>

                <div className="profile-form-row">
                  <div className="profile-form-group profile-form-full">
                    <label className="profile-form-label">Address</label>
                    <textarea
                      name="address"
                      className="profile-form-textarea"
                      value={profileData.address}
                      onChange={handleProfileChange}
                      disabled={isUpdatingProfile}
                      placeholder="Enter your address"
                      rows="3"
                    />
                  </div>
                </div>

                <div className="profile-form-actions">
                  <button 
                    className="profile-cancel-btn"
                    onClick={handleCancelEdit}
                    disabled={isUpdatingProfile}
                  >
                    Cancel
                  </button>
                  <button 
                    className="profile-save-btn"
                    onClick={handleSaveProfile}
                    disabled={isUpdatingProfile}
                  >
                    {isUpdatingProfile ? 'Saving...' : 'Save Changes'}
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      );
      
    default:
      return <div>Dashboard Content</div>;
  }
};

  return (
    <div className="main-container">
      <div className={`sidebar ${sidebarOpen ? 'sidebar-open' : ''} ${sidebarCollapsed ? 'sidebar-collapsed' : ''}`}>
        <div className="sidebar-header">
          <div className="logo-section">
            <div className="logo-icon">
              <i className="brand-icon">🏛️</i>
            </div>
            {!sidebarCollapsed && <h2 className="sidebar-brand">CIVICVOICE</h2>}
          </div>
          
          <button className="sidebar-toggle-btn desktop-only" onClick={toggleSidebarCollapse}>
            <span className="toggle-icon">
              {sidebarCollapsed ? '»' : '«'}
            </span>
          </button>
        </div>
        
        <nav className="sidebar-nav">
          <ul className="sidebar-menu">
            {menuItems.map((item) => (
              <li key={item.id} className={activeSection === item.id ? 'active' : ''}>
                <button 
                  className="sidebar-link"
                  onClick={() => handleSectionChange(item.id)}
                  title={sidebarCollapsed ? item.label : ''}
                >
                  <span className="sidebar-icon">{item.icon}</span>
                  {!sidebarCollapsed && <span className="sidebar-text">{item.label}</span>}
                </button>
              </li>
            ))}
          </ul>
        </nav>
      </div>

      {sidebarOpen && <div className="sidebar-overlay" onClick={toggleSidebar}></div>}

      <div className={`main-content-wrapper ${sidebarOpen ? 'sidebar-open' : ''} ${sidebarCollapsed ? 'sidebar-collapsed' : ''}`}>
        <header className="main-header">
          <div className="header-content">
            <div className="header-left">
              <button className="hamburger-menu mobile-only" onClick={toggleSidebar}>
                <span></span>
                <span></span>
                <span></span>
              </button>
              <h1 className="page-title">
                {activeSection === 'issues' ? 'Issues' : activeSection.charAt(0).toUpperCase() + activeSection.slice(1)}
              </h1>
            </div>
            <nav className="main-nav">
              <ul className="nav-list">
                <li>
                  <button 
                    className={`nav-link ${activeNavTab === 'home' ? 'active' : ''}`}
                    onClick={() => handleNavTabChange('home')}
                  >
                    Home
                  </button>
                </li>
                <li>
                  <button 
                    className={`nav-link ${activeNavTab === 'issues' ? 'active' : ''}`}
                    onClick={() => handleNavTabChange('issues')}
                  >
                    Issues
                  </button>
                </li>
              </ul>
            </nav>
            <div className="header-right">
              {user?.role === 'admin' && (
                <span className="admin-badge">Admin</span>
              )}
              <button className="logout-btn" onClick={() => {
                onLogout();
                navigate('/login');
              }}>
                Logout
              </button>
            </div>
          </div>
        </header>

        <main className="main-content">
          {renderContent()}
        </main>

        <footer className="main-footer">
          <div className="container">
            <div className="footer-content">
              <div className="footer-section">
                <h4 className="footer-title">CivicVoice</h4>
                <p className="footer-text">
                  Empowering communities through civic engagement and transparent governance.
                </p>
              </div>
              <div className="footer-section">
                <h4 className="footer-title">Quick Links</h4>
                <ul className="footer-links">
                  <li><a href="#about">About Us</a></li>
                  <li><a href="#contact">Contact</a></li>
                  <li><a href="#privacy">Privacy Policy</a></li>
                  <li><a href="#terms">Terms of Service</a></li>
                </ul>
              </div>
              <div className="footer-section">
                <h4 className="footer-title">Connect</h4>
                <div className="social-links">
                  <a href="#" className="social-link">📘</a>
                  <a href="#" className="social-link">🦅</a>
                  <a href="#" className="social-link">📸</a>
                  <a href="#" className="social-link">💼</a>
                </div>
              </div>
            </div>
            <div className="footer-bottom">
              <p>&copy; 2025 CivicVoice. All rights reserved.</p>
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
};

export default Main;