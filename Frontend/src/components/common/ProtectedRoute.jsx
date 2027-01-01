import { useEffect, useState } from 'react';
import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { getCurrentUser } from '../../services/api';

export default function ProtectedRoute() {
  const location = useLocation();
  const token = sessionStorage.getItem('gramsetu_token');
  const [status, setStatus] = useState(token ? 'checking' : 'unauthenticated');

  useEffect(() => {
    let active = true;

    const handleExpired = () => {
      if (active) setStatus('unauthenticated');
    };
    window.addEventListener('gramsetuAuthExpired', handleExpired);

    if (!token) {
      return () => {
        active = false;
        window.removeEventListener('gramsetuAuthExpired', handleExpired);
      };
    }

    getCurrentUser(token)
      .then((user) => {
        if (!active) return;
        sessionStorage.setItem('gramsetu_user', JSON.stringify(user));
        setStatus('authenticated');
      })
      .catch((error) => {
        if (!active) return;
        if (error.response?.status === 401) {
          sessionStorage.removeItem('gramsetu_token');
          sessionStorage.removeItem('gramsetu_user');
          setStatus('unauthenticated');
        } else {
          // If backend is temporarily unreachable, keep token rather than logging out
          setStatus('authenticated');
        }
      });

    return () => {
      active = false;
      window.removeEventListener('gramsetuAuthExpired', handleExpired);
    };
  }, [token]);

  if (!token || status === 'unauthenticated') {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  return <Outlet />;
}
