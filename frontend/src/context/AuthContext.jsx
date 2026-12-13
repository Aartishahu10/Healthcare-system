import { createContext, useContext, useEffect, useState } from "react";
import { api } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!localStorage.getItem("healthcare_token")) {
      setLoading(false);
      return;
    }
    api("/auth/me").then(({ user }) => setUser(user)).catch(() => logout()).finally(() => setLoading(false));
  }, []);

  function logout() {
    localStorage.removeItem("healthcare_token");
    setUser(null);
  }

  async function login(email, password) {
    const data = await api("/auth/login", {
      method: "POST", body: JSON.stringify({ email, password })
    });
    localStorage.setItem("healthcare_token", data.access_token);
    setUser(data.user);
  }

  return <AuthContext.Provider value={{ user, loading, login, logout }}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);

