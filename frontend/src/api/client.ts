import axios from "axios";

export const api = axios.create({
  baseURL: "http://localhost:8000",
});

// attach the saved token to every request, if we have one
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// if the token is missing/expired/invalid, the backend returns 401 - send
// the user back to login cleanly instead of leaving a broken dashboard
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && window.location.pathname !== "/login") {
      localStorage.removeItem("token");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);
