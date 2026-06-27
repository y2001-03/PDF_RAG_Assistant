import axios from "axios";

export const apiClient = axios.create({
  baseURL: "http://127.0.0.1:8001/api/v1",
  timeout: 30000
});
