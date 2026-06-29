import { API_BASE } from "./constants";
import type {
  CostReport,
  DependencyEdge,
  GraphData,
  MigrationPlan,
  Report,
  ServiceNode,
  Phase,
} from "./types";

// --- Session type (not yet in shared types) ---

export interface Session {
  id: string;
  currentPhase: Phase;
  sourceCloud: string | null;
  projectId: string | null;
  createdAt: string;
}

// --- Error handling ---

export class ApiError extends Error {
  constructor(
    public status: number,
    public statusText: string,
    public body?: unknown
  ) {
    super(`API Error ${status}: ${statusText}`);
    this.name = "ApiError";
  }
}

// --- API Client ---

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE) {
    this.baseUrl = baseUrl;
  }

  private async request<T>(
    path: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${path}`;
    const headers: HeadersInit = {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    };

    const response = await fetch(url, { ...options, headers });

    if (!response.ok) {
      let body: unknown;
      try {
        body = await response.json();
      } catch {
        // body may not be JSON
      }
      throw new ApiError(response.status, response.statusText, body);
    }

    // Handle 204 No Content
    if (response.status === 204) {
      return undefined as unknown as T;
    }

    return response.json() as Promise<T>;
  }

  private async requestBlob(
    path: string,
    options: RequestInit = {}
  ): Promise<Blob> {
    const url = `${this.baseUrl}${path}`;
    const headers: HeadersInit = {
      ...(options.headers || {}),
    };

    const response = await fetch(url, { ...options, headers });

    if (!response.ok) {
      throw new ApiError(response.status, response.statusText);
    }

    return response.blob();
  }

  // --- Session ---

  async createSession(): Promise<Session> {
    return this.request<Session>("/api/v1/sessions", { method: "POST" });
  }

  async getSession(id: string): Promise<Session> {
    return this.request<Session>(`/api/v1/sessions/${id}`);
  }

  // --- Graph ---

  async getGraph(sessionId: string): Promise<GraphData> {
    return this.request<GraphData>(`/api/v1/sessions/${sessionId}/graph`);
  }

  async addNode(
    sessionId: string,
    node: Partial<ServiceNode>
  ): Promise<ServiceNode> {
    return this.request<ServiceNode>(
      `/api/v1/sessions/${sessionId}/graph/nodes`,
      {
        method: "POST",
        body: JSON.stringify(node),
      }
    );
  }

  async removeNode(sessionId: string, nodeId: string): Promise<void> {
    return this.request<void>(
      `/api/v1/sessions/${sessionId}/graph/nodes/${nodeId}`,
      { method: "DELETE" }
    );
  }

  async addEdge(
    sessionId: string,
    edge: Partial<DependencyEdge>
  ): Promise<DependencyEdge> {
    return this.request<DependencyEdge>(
      `/api/v1/sessions/${sessionId}/graph/edges`,
      {
        method: "POST",
        body: JSON.stringify(edge),
      }
    );
  }

  async removeEdge(sessionId: string, edgeId: string): Promise<void> {
    return this.request<void>(
      `/api/v1/sessions/${sessionId}/graph/edges/${edgeId}`,
      { method: "DELETE" }
    );
  }

  // --- Cost ---

  async getCostReport(sessionId: string): Promise<CostReport> {
    return this.request<CostReport>(`/api/v1/sessions/${sessionId}/cost`);
  }

  // --- Plan ---

  async getPlan(sessionId: string): Promise<MigrationPlan> {
    return this.request<MigrationPlan>(`/api/v1/sessions/${sessionId}/plan`);
  }

  async approvePlan(sessionId: string): Promise<void> {
    return this.request<void>(`/api/v1/sessions/${sessionId}/plan/approve`, {
      method: "POST",
    });
  }

  async modifyPlan(
    sessionId: string,
    changes: string
  ): Promise<MigrationPlan> {
    return this.request<MigrationPlan>(
      `/api/v1/sessions/${sessionId}/plan/modify`,
      {
        method: "POST",
        body: JSON.stringify({ changes }),
      }
    );
  }

  // --- Report ---

  async getReport(sessionId: string): Promise<Report> {
    return this.request<Report>(`/api/v1/sessions/${sessionId}/report`);
  }

  async exportReport(
    sessionId: string,
    format: "json" | "pdf"
  ): Promise<Blob> {
    return this.requestBlob(
      `/api/v1/sessions/${sessionId}/report/export?format=${format}`
    );
  }

  // --- Health ---

  async health(): Promise<{ status: string; version: string; deployed_at: string }> {
    return this.request<{ status: string; version: string; deployed_at: string }>(
      "/api/v1/health"
    );
  }
}

export const apiClient = new ApiClient();
