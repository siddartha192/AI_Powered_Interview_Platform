
  import axios from "axios";

  const api = axios.create({
    baseURL:
      import.meta.env.VITE_API_BASE_URL ||
      "http://127.0.0.1:8000",

    headers: {
      "Content-Type": "application/json",
    },

    timeout: 30000,
  });

  // Attach JWT token to requests when available.
  api.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem("access_token");

      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }

      if (config.data instanceof FormData) {
        delete config.headers["Content-Type"];
      }

      return config;
    },
    (error) => Promise.reject(error)
  );

  // Centralized API error handling.
  api.interceptors.response.use(
    (response) => response,

    (error) => {
      if (error.response) {
        console.error(
          "API Error:",
          error.response.status,
          error.response.data
        );
      } else if (error.request) {
        console.error(
          "Backend is not responding. Check whether FastAPI is running."
        );
      } else {
        console.error("Request configuration error:", error.message);
      }

      return Promise.reject(error);
    }
  );

  export default api;
