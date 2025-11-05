import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import Login from './Login.jsx';
import Signup from './Signup.jsx';
import Main from './Main1.jsx';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  const SESSION_DURATION = 1 * 60 * 60 * 1000; // 1 hour in milliseconds
  const USER_SESSION_KEY = 'civicvoice_user_session';
  const SESSION_TIMESTAMP_KEY = 'civicvoice_session_timestamp';

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = () => {
    try {
      const savedUser = localStorage.getItem(USER_SESSION_KEY);
      const sessionTimestamp = localStorage.getItem(SESSION_TIMESTAMP_KEY);
      
      if (savedUser && sessionTimestamp) {
        const userData = JSON.parse(savedUser);
        const timestamp = parseInt(sessionTimestamp);
        const currentTime = Date.now();
        
        if (currentTime - timestamp < SESSION_DURATION) {
          setIsAuthenticated(true);
          setUser({
            ...userData,
            role: userData.role || 'user'
          });
        } else {
          clearSession();
        }
      }
    } catch (error) {
      console.error('Error checking auth status:', error);
      clearSession();
    } finally {
      setIsLoading(false);
    }
  };

  const saveSession = (userData) => {
    try {
      localStorage.setItem(USER_SESSION_KEY, JSON.stringify(userData));
      localStorage.setItem(SESSION_TIMESTAMP_KEY, Date.now().toString());
    } catch (error) {
      console.error('Error saving session:', error);
    }
  };

  const clearSession = () => {
    try {
      localStorage.removeItem(USER_SESSION_KEY);
      localStorage.removeItem(SESSION_TIMESTAMP_KEY);
    } catch (error) {
      console.error('Error clearing session:', error);
    }
  };

  const handleLogin = (userData) => {
    console.log('Login successful:', userData);
    const userWithRole = {
      ...userData,
      role: userData.role || 'user'
    };
    
    setIsAuthenticated(true);
    setUser(userWithRole);
    saveSession(userWithRole);
  };

  const handleSignup = (userData) => {
    console.log('Signup successful:', userData);
    const userWithRole = {
      ...userData,
      role: userData.role || 'user'
    };
    
    setIsAuthenticated(true);
    setUser(userWithRole);
    saveSession(userWithRole);
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    setUser(null);
    clearSession();
  };

  const LoadingSpinner = () => (
    <div className="app-container">
      <div className="app-loading-container">
        <div className="app-spinner"></div>
        <p className="app-loading-text">Loading CivicVoice...</p>
      </div>
    </div>
  );

  if (isLoading) {
    return <LoadingSpinner />;
  }

  return (
    <Router>
      <div className="app-container">
        <Routes>
          <Route 
            path="/" 
            element={
              isAuthenticated 
                ? <Navigate to="/dashboard/home" replace /> 
                : <Navigate to="/login" replace />
            } 
          />

          <Route 
            path="/login" 
            element={
              isAuthenticated 
                ? <Navigate to="/dashboard/home" replace />
                : <Login onLogin={handleLogin} />
            } 
          />

          <Route 
            path="/signup" 
            element={
              isAuthenticated 
                ? <Navigate to="/dashboard/home" replace />
                : <Signup onSignup={handleSignup} />
            } 
          />

          {/* Dashboard home route */}
          <Route 
            path="/dashboard/home" 
            element={
              isAuthenticated 
                ? <Main user={user} onLogout={handleLogout} /> 
                : <Navigate to="/login" replace />
            } 
          />

          {/* Issues route with optional category parameter */}
          <Route 
            path="/dashboard/issues" 
            element={
              isAuthenticated 
                ? <Main user={user} onLogout={handleLogout} /> 
                : <Navigate to="/login" replace />
            } 
          />

          {/* Other dashboard routes */}
          <Route 
            path="/dashboard/categories" 
            element={
              isAuthenticated 
                ? <Main user={user} onLogout={handleLogout} /> 
                : <Navigate to="/login" replace />
            } 
          />

          <Route 
            path="/dashboard/myposts" 
            element={
              isAuthenticated 
                ? <Main user={user} onLogout={handleLogout} /> 
                : <Navigate to="/login" replace />
            } 
          />

          <Route 
            path="/dashboard/profile" 
            element={
              isAuthenticated 
                ? <Main user={user} onLogout={handleLogout} /> 
                : <Navigate to="/login" replace />
            } 
          />

          <Route 
            path="/dashboard/report" 
            element={
              isAuthenticated 
                ? <Main user={user} onLogout={handleLogout} /> 
                : <Navigate to="/login" replace />
            } 
          />


          <Route path="/dashboard/analytics"
           element={
           <Main user={user} onLogout={handleLogout} />} />

          {/* Default dashboard redirect */}
          <Route 
            path="/dashboard" 
            element={
              isAuthenticated 
                ? <Navigate to="/dashboard/home" replace /> 
                : <Navigate to="/login" replace />
            } 
          />

          {/* Catch all other routes */}
          <Route 
            path="*" 
            element={
              isAuthenticated 
                ? <Navigate to="/dashboard/home" replace />
                : <Navigate to="/login" replace />
            }
          />
        </Routes>
      </div>
    </Router>
  );
}

export default App;