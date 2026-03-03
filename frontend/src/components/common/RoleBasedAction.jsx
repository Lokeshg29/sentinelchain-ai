import { useAuth } from '../../context/AuthContext';

/**
 * Conditional rendering wrapper based on user role
 * Only renders children if user has one of the allowed roles
 */
const RoleBasedAction = ({ allowedRoles, children, fallback = null }) => {
  const { user } = useAuth();
  
  if (!user || !allowedRoles.includes(user.role)) {
    return fallback;
  }
  
  return children;
};

export default RoleBasedAction;
