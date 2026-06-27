/**
 * SentinelAI — API Client
 *
 * Centralized HTTP client for communicating with the FastAPI backend.
 * Handles auth token management, request/response intercepting, and error handling.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

interface ApiOptions {
  method?: string;
  body?: any;
  headers?: Record<string, string>;
  isFormData?: boolean;
}

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }

  private getToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("sentinel_token");
  }

  setToken(token: string): void {
    if (typeof window !== "undefined") {
      localStorage.setItem("sentinel_token", token);
    }
  }

  clearToken(): void {
    if (typeof window !== "undefined") {
      localStorage.removeItem("sentinel_token");
      localStorage.removeItem("sentinel_user");
    }
  }

  getUser(): any | null {
    if (typeof window === "undefined") return null;
    const user = localStorage.getItem("sentinel_user");
    return user ? JSON.parse(user) : null;
  }

  setUser(user: any): void {
    if (typeof window !== "undefined") {
      localStorage.setItem("sentinel_user", JSON.stringify(user));
    }
  }

  async request<T = any>(endpoint: string, options: ApiOptions = {}): Promise<T> {
    const { method = "GET", body, headers = {}, isFormData = false } = options;

    const token = this.getToken();
    const requestHeaders: Record<string, string> = {
      ...headers,
    };

    if (token) {
      requestHeaders["Authorization"] = `Bearer ${token}`;
    }

    if (!isFormData && body) {
      requestHeaders["Content-Type"] = "application/json";
    }

    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      method,
      headers: requestHeaders,
      body: isFormData ? body : body ? JSON.stringify(body) : undefined,
    });

    if (response.status === 401) {
      this.clearToken();
      if (typeof window !== "undefined") {
        window.location.href = "/login";
      }
      throw new Error("Unauthorized");
    }

    if (response.status === 204) {
      return undefined as any;
    }

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || `API error: ${response.status}`);
    }

    return data;
  }

  // Auth endpoints
  async login(email: string, password: string) {
    const data = await this.request("/auth/login", {
      method: "POST",
      body: { email, password },
    });
    this.setToken(data.access_token);
    this.setUser(data.user);
    return data;
  }

  async register(email: string, username: string, password: string, fullName?: string) {
    const data = await this.request("/auth/register", {
      method: "POST",
      body: { email, username, password, full_name: fullName },
    });
    this.setToken(data.access_token);
    this.setUser(data.user);
    return data;
  }

  async getMe() {
    return this.request("/auth/me");
  }

  // Upload endpoints
  async uploadFile(file: File) {
    const formData = new FormData();
    formData.append("file", file);
    return this.request("/uploads/", {
      method: "POST",
      body: formData,
      isFormData: true,
    });
  }

  async getUploads(skip = 0, limit = 50) {
    return this.request(`/uploads/?skip=${skip}&limit=${limit}`);
  }

  async getUpload(id: number) {
    return this.request(`/uploads/${id}`);
  }

  async deleteUpload(id: number) {
    return this.request(`/uploads/${id}`, { method: "DELETE" });
  }

  // Incident endpoints
  async analyzeUpload(uploadId: number) {
    return this.request("/incidents/analyze", {
      method: "POST",
      body: { upload_id: uploadId },
    });
  }

  async getIncidents(skip = 0, limit = 50) {
    return this.request(`/incidents/?skip=${skip}&limit=${limit}`);
  }

  async getIncident(id: number) {
    return this.request(`/incidents/${id}`);
  }

  async getDashboardStats() {
    return this.request("/incidents/stats");
  }

  // Report endpoints
  async generateReport(incidentId: number, type = "full", format = "pdf") {
    return this.request(`/reports/generate/${incidentId}`, {
      method: "POST",
      body: { report_type: type, format },
    });
  }

  async getReports(skip = 0, limit = 50) {
    return this.request(`/reports/?skip=${skip}&limit=${limit}`);
  }

  async downloadReport(reportId: number) {
    const token = this.getToken();
    const response = await fetch(`${this.baseUrl}/reports/${reportId}/download`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!response.ok) throw new Error("Download failed");
    return response.blob();
  }

  // Chat endpoints
  async createChat(title?: string, incidentId?: number) {
    return this.request("/chat/", {
      method: "POST",
      body: { title: title || "New Chat", incident_id: incidentId || null },
    });
  }

  async sendMessage(chatId: number, content: string) {
    return this.request(`/chat/${chatId}/message`, {
      method: "POST",
      body: { content },
    });
  }

  async getChatMessages(chatId: number) {
    return this.request(`/chat/${chatId}/messages`);
  }

  async getChats(skip = 0, limit = 50) {
    return this.request(`/chat/?skip=${skip}&limit=${limit}`);
  }

  // Health
  async healthCheck() {
    return this.request("/health");
  }
}

export const api = new ApiClient(API_BASE_URL);
export default api;
