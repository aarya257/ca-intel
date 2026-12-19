import { CaseItem, mockCases } from "./mock-data";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchCases(): Promise<CaseItem[]> {
  try {
    const res = await fetch(`${API_BASE}/cases`, { cache: "no-store" });
    if (!res.ok) throw new Error("Backend not ready");
    return await res.json();
  } catch {
    return mockCases;
  }
}

export async function fetchCaseById(id: string): Promise<CaseItem | undefined> {
  try {
    const res = await fetch(`${API_BASE}/cases/${id}`, { cache: "no-store" });
    if (!res.ok) throw new Error("Backend not ready");
    return await res.json();
  } catch {
    return mockCases.find((c) => c.id === id);
  }
}

export async function approveCase(id: string, decision: "Approved" | "In Review") {
  try {
    const res = await fetch(`${API_BASE}/cases/${id}/decision`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: decision }),
    });
    if (!res.ok) throw new Error("Backend not ready");
    return await res.json();
  } catch {
    return { id, status: decision, mocked: true };
  }
}

export async function uploadNotice(formData: FormData) {
  try {
    const res = await fetch(`${API_BASE}/cases`, {
      method: "POST",
      body: formData,
    });
    if (!res.ok) throw new Error("Backend not ready");
    return await res.json();
  } catch {
    return { id: "CASE-101", mocked: true };
  }
}