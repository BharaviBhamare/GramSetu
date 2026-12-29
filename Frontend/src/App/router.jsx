
import { createBrowserRouter } from 'react-router-dom';

import MainLayout from '../components/layout/MainLayout';
import ProtectedRoute from '../components/common/ProtectedRoute';

import Home from '../features/dashboard/Home';
import Login from '../features/authentication/Login';
import Register from '../features/authentication/Register';
import Dashboard from '../features/dashboard/Dashboard';
import Profile from '../features/authentication/Profile';

import Assistant from '../features/assistant/Assistant';

import Schemes from '../features/schemes/Schemes';
import CategorySchemes from '../features/schemes/CategorySchemes';

import BenefitNetwork from '../features/benefit-network/BenefitNetwork';
import MyJourney from '../features/benefit-journey/MyJourney';
import DocumentStudio from '../features/documents/DocumentStudio';
import DigiLocker from '../features/digilocker/DigiLocker';
import CentresPage from '../features/nearby-centres/CentresPage';
import MyApplications from '../features/applications/MyApplications';
import SavedBenefits from '../features/saved-benefits/SavedBenefits';
import EligibilityExplorer from '../features/eligibility/EligibilityExplorer';

const router = createBrowserRouter([
  { path: '/login', element: <Login /> },
  { path: '/register', element: <Register /> },

  {
    element: <MainLayout />,
    children: [
      { path: '/', element: <Home /> },

      // Public pages
      { path: '/schemes', element: <Schemes /> },
      { path: '/schemes/:category', element: <CategorySchemes /> },
      { path: '/eligibility', element: <EligibilityExplorer /> },
      { path: '/assistant', element: <Assistant /> },
      { path: '/benefit-network', element: <BenefitNetwork /> },
      { path: '/nearby-centres', element: <CentresPage /> },

      // Protected pages
      {
        element: <ProtectedRoute />,
        children: [
          { path: '/dashboard', element: <Dashboard /> },
          { path: '/profile', element: <Profile /> },
          { path: '/my-journey', element: <MyJourney /> },
          { path: '/documents', element: <DocumentStudio /> },
          { path: '/digilocker', element: <DigiLocker /> },
          { path: '/my-applications', element: <MyApplications /> },
          { path: '/saved-benefits', element: <SavedBenefits /> },
        ],
      },
    ],
  },
]);

export default router;
