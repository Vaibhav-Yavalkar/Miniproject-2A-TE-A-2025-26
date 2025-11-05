import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import '../styles/Login.css';

const Login = ({ onLogin }) => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    username: '',
    password: ''
  });
  const [showPassword, setShowPassword] = useState(false);
  const [errors, setErrors] = useState({});
  
  // Forgot Password Modal States
  const [showForgotPasswordModal, setShowForgotPasswordModal] = useState(false);
  const [forgotPasswordData, setForgotPasswordData] = useState({
    email: '',
    newPassword: '',
    confirmPassword: ''
  });
  const [forgotPasswordErrors, setForgotPasswordErrors] = useState({});
  const [forgotPasswordStep, setForgotPasswordStep] = useState(1); // 1: email, 2: password
  const [isSubmittingForgotPassword, setIsSubmittingForgotPassword] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const handleForgotPasswordChange = (e) => {
    const { name, value } = e.target;
    setForgotPasswordData(prev => ({
      ...prev,
      [name]: value
    }));
    // Clear error when user starts typing
    if (forgotPasswordErrors[name]) {
      setForgotPasswordErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.username.trim()) {
      newErrors.username = 'Username is required';
    }
    
    if (!formData.password) {
      newErrors.password = 'Password is required';
    } else if (formData.password.length < 6) {
      newErrors.password = 'Password must be at least 6 characters';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const validateForgotPasswordForm = () => {
    const newErrors = {};
    
    if (forgotPasswordStep === 1) {
      // Email validation
      if (!forgotPasswordData.email.trim()) {
        newErrors.email = 'Email is required';
      } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(forgotPasswordData.email)) {
        newErrors.email = 'Please enter a valid email address';
      }
    } else if (forgotPasswordStep === 2) {
      // Password validation
      if (!forgotPasswordData.newPassword) {
        newErrors.newPassword = 'New password is required';
      } else if (forgotPasswordData.newPassword.length < 6) {
        newErrors.newPassword = 'Password must be at least 6 characters';
      }
      
      if (!forgotPasswordData.confirmPassword) {
        newErrors.confirmPassword = 'Please confirm your password';
      } else if (forgotPasswordData.newPassword !== forgotPasswordData.confirmPassword) {
        newErrors.confirmPassword = 'Passwords do not match';
      }
    }

    setForgotPasswordErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (validateForm()) {
      try {
        const res = await fetch("http://localhost:5000/api/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            username: formData.username,
            password: formData.password
          })
        });
        const data = await res.json();
        if (res.ok) {
          // Pass user data with role to parent component
          onLogin({
            ...data.user,
            role: data.user.role || 'user' // Ensure role is included, default to 'user'
          });
          navigate('/dashboard'); // Navigate to dashboard after successful login
        } else {
          alert(data.error || "Login failed");
        }
      } catch (err) {
        console.error(err);
        alert("Network error. Please try again.");
      }
    }
  };

  const handleForgotPasswordSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForgotPasswordForm()) {
      return;
    }

    if (forgotPasswordStep === 1) {
      // Move to step 2 - password reset
      setForgotPasswordStep(2);
      setForgotPasswordErrors({});
    } else if (forgotPasswordStep === 2) {
      // Submit the password reset
      setIsSubmittingForgotPassword(true);
      
      try {
        const res = await fetch("http://localhost:5000/api/forgot_password", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            email: forgotPasswordData.email,
            new_password: forgotPasswordData.newPassword
          })
        });
        
        const data = await res.json();
        
        if (res.ok) {
          alert(`Password reset successful! You can now login with your new password.`);
          closeForgotPasswordModal();
        } else {
          setForgotPasswordErrors({ submit: data.error || "Password reset failed" });
        }
      } catch (err) {
        console.error(err);
        setForgotPasswordErrors({ submit: "Network error. Please try again." });
      } finally {
        setIsSubmittingForgotPassword(false);
      }
    }
  };

  const togglePasswordVisibility = () => {
    setShowPassword(!showPassword);
  };

  const openForgotPasswordModal = () => {
    setShowForgotPasswordModal(true);
    setForgotPasswordStep(1);
    setForgotPasswordData({
      email: '',
      newPassword: '',
      confirmPassword: ''
    });
    setForgotPasswordErrors({});
  };

  const closeForgotPasswordModal = () => {
    setShowForgotPasswordModal(false);
    setForgotPasswordStep(1);
    setForgotPasswordData({
      email: '',
      newPassword: '',
      confirmPassword: ''
    });
    setForgotPasswordErrors({});
    setIsSubmittingForgotPassword(false);
  };

  const goBackToEmailStep = () => {
    setForgotPasswordStep(1);
    setForgotPasswordErrors({});
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <div className="logo-container">
            <div className="logo-icon">
              <i className="user-icon">👤</i>
            </div>
          </div>
          <h1 className="brand-title">CIVICVOICE</h1>
          <p className="login-subtitle">Welcome back! Please sign in to your account.</p>
        </div>

        <form className="login-form" onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Username</label>
            <div className="input-container">
              <i className="input-icon user-icon">👤</i>
              <input
                type="text"
                name="username"
                value={formData.username}
                onChange={handleChange}
                className={`form-input ${errors.username ? 'error' : ''}`}
                placeholder="Enter your username"
              />
            </div>
            {errors.username && <span className="error-message">{errors.username}</span>}
          </div>

          <div className="form-group">
            <label className="form-label">Password</label>
            <div className="input-container">
              <i className="input-icon lock-icon">🔒</i>
              <input
                type={showPassword ? "text" : "password"}
                name="password"
                value={formData.password}
                onChange={handleChange}
                className={`form-input ${errors.password ? 'error' : ''}`}
                placeholder="Enter your password"
              />
              <button
                type="button"
                className="password-toggle"
                onClick={togglePasswordVisibility}
              >
                {showPassword ? '👁️' : '👁️‍🗨️'}
              </button>
            </div>
            {errors.password && <span className="error-message">{errors.password}</span>}
          </div>

          <div className="forgot-password">
            <button type="button" className="forgot-link" onClick={openForgotPasswordModal}>
              Forgot Password?
            </button>
          </div>

          <button type="submit" className="login-btn">
            Login
          </button>

          <div className="switch-form">
            <span className="switch-text">New to CivicVoice? </span>
            <Link to="/signup" className="switch-link">
              Register here
            </Link>
          </div>
        </form>
      </div>

      {/* Forgot Password Modal */}
      {showForgotPasswordModal && (
        <div className="modal-overlay" onClick={closeForgotPasswordModal}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2 className="modal-title">
                {forgotPasswordStep === 1 ? 'Reset Password' : 'Set New Password'}
              </h2>
              <button className="modal-close" onClick={closeForgotPasswordModal}>
                ×
              </button>
            </div>

            <form className="modal-form" onSubmit={handleForgotPasswordSubmit}>
              {forgotPasswordStep === 1 ? (
                <>
                  <p className="modal-description">
                    Enter your registered email address to reset your password.
                  </p>
                  
                  <div className="form-group">
                    <label className="form-label">Email Address</label>
                    <div className="input-container">
                      <i className="input-icon">📧</i>
                      <input
                        type="email"
                        name="email"
                        value={forgotPasswordData.email}
                        onChange={handleForgotPasswordChange}
                        className={`form-input ${forgotPasswordErrors.email ? 'error' : ''}`}
                        placeholder="Enter your email address"
                        autoFocus
                      />
                    </div>
                    {forgotPasswordErrors.email && (
                      <span className="error-message">{forgotPasswordErrors.email}</span>
                    )}
                  </div>

                  <button type="submit" className="modal-submit-btn">
                    Continue
                  </button>
                </>
              ) : (
                <>
                  <p className="modal-description">
                    Enter your new password for <strong>{forgotPasswordData.email}</strong>
                  </p>

                  <div className="form-group">
                    <label className="form-label">New Password</label>
                    <div className="input-container">
                      <i className="input-icon">🔒</i>
                      <input
                        type="password"
                        name="newPassword"
                        value={forgotPasswordData.newPassword}
                        onChange={handleForgotPasswordChange}
                        className={`form-input ${forgotPasswordErrors.newPassword ? 'error' : ''}`}
                        placeholder="Enter new password"
                        autoFocus
                      />
                    </div>
                    {forgotPasswordErrors.newPassword && (
                      <span className="error-message">{forgotPasswordErrors.newPassword}</span>
                    )}
                  </div>

                  <div className="form-group">
                    <label className="form-label">Confirm New Password</label>
                    <div className="input-container">
                      <i className="input-icon">🔒</i>
                      <input
                        type="password"
                        name="confirmPassword"
                        value={forgotPasswordData.confirmPassword}
                        onChange={handleForgotPasswordChange}
                        className={`form-input ${forgotPasswordErrors.confirmPassword ? 'error' : ''}`}
                        placeholder="Confirm new password"
                      />
                    </div>
                    {forgotPasswordErrors.confirmPassword && (
                      <span className="error-message">{forgotPasswordErrors.confirmPassword}</span>
                    )}
                  </div>

                  {forgotPasswordErrors.submit && (
                    <div className="error-message modal-error">
                      {forgotPasswordErrors.submit}
                    </div>
                  )}

                  <div className="modal-actions">
                    <button
                      type="button"
                      className="modal-back-btn"
                      onClick={goBackToEmailStep}
                      disabled={isSubmittingForgotPassword}
                    >
                      Back
                    </button>
                    <button
                      type="submit"
                      className="modal-submit-btn"
                      disabled={isSubmittingForgotPassword}
                    >
                      {isSubmittingForgotPassword ? 'Resetting...' : 'Reset Password'}
                    </button>
                  </div>
                </>
              )}
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Login;