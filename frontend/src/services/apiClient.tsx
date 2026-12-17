import axios from "axios";

const api = axios.create({
  baseURL: "/api",
    withCredentials: true, // Allow cookies to be sent with requests
    headers:{
        'Content-Type': "application/json"
    }
});

api.interceptors.request.use((cfg) => {
  cfg.headers["X-Frontend-Origin"] = window.location.origin;
  return cfg;
});

export default api