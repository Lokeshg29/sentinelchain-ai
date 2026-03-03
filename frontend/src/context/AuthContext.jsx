import { createContext, useState, useContext, useEffect } from 'react';

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);

  // Load user from localStorage on mount
  useEffect(() => {
    const savedUser = localStorage.getItem('sentinelchain_user');
    if (savedUser) {
      setUser(JSON.parse(savedUser));
    }
  }, []);

  const login = (role) => {
    // Mock user data based on role
    const users = {
      supplier: {
        user_id: 'SUP01',
        role: 'SUPPLIER',
        actor_id: 'SUP01',
        name: 'Mumbai Suppliers Ltd',
        email: 'supplier@mumbai.com'
      },
      carrier: {
        user_id: 'CAR01',
        role: 'CARRIER',
        actor_id: 'CAR01',
        name: 'Express Logistics',
        email: 'carrier@express.com'
      },
      distributor: {
        user_id: 'DIS01',
        role: 'DISTRIBUTOR',
        actor_id: 'DIS01',
        name: 'Delhi Distribution Center',
        email: 'distributor@delhi.com'
      },
      admin: {
        user_id: 'ADMIN01',
        role: 'ADMIN',
        actor_id: 'ADMIN01',
        name: 'System Administrator',
        email: 'admin@sentinelchain.com'
      }
    };

    const userData = users[role.toLowerCase()];
    setUser(userData);
    localStorage.setItem('sentinelchain_user', JSON.stringify(userData));
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('sentinelchain_user');
  };

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};
