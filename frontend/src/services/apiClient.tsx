import axios from "axios";

const api = axios.create({
    baseURL: "http://localhost:8000",
    withCredentials: true, // Allow cookies to be sent with requests
    headers:{
        'Content-Type': "application/json"
    }
});

export default api