import type { ChatResponse, DesignSpec, GenerateResponse, HistoryItem, ImageVariant, PriceBreakdown } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:5050";

async function fetchJson<T>(path: string, body?: unknown): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: body ? "POST" : "GET",
    headers: {
      "Content-Type": "application/json",
    },
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`API ${response.status}: ${text}`);
  }

  return response.json();
}

export async function chatAssistant(
  message: string,
  history: Array<{ role: string; text: string }> = [],
  designSpec?: DesignSpec,
) {
  return fetchJson<ChatResponse>("/api/ai/chat", {
    message,
    history: history.map((item) => ({ role: item.role, text: item.text })),
    design_spec: designSpec,
  });
}

export async function generateDesign(
  prompt: string,
  jewelry_type: string,
  options: Record<string, unknown>,
) {
  return fetchJson<GenerateResponse>("/api/ai/generate", {
    prompt,
    jewelry_type,
    options,
  });
}

export async function estimatePrice(design_spec: DesignSpec) {
  return fetchJson<PriceBreakdown>("/api/ai/price", {
    design_spec,
  });
}

export async function saveDesign(
  title: string,
  prompt: string,
  design_spec: DesignSpec,
  images: ImageVariant[],
  price: PriceBreakdown,
) {
  return fetchJson<{ design_id: string; created_at: string; success: boolean }>("/api/ai/save-design", {
    title,
    prompt,
    design_spec,
    images,
    price,
  });
}

export async function downloadPdf(
  title: string,
  prompt: string,
  design_spec: DesignSpec,
  images: ImageVariant[],
  price: PriceBreakdown,
) {
  return fetchJson<{ pdfBase64: string }>("/api/ai/export-pdf", {
    title,
    prompt,
    design_spec,
    images,
    price,
  });
}

export async function fetchHistory() {
  return fetchJson<{ designs: HistoryItem[] }>("/api/ai/history");
}

export async function placeOrder(
  price: PriceBreakdown,
  design_spec?: DesignSpec,
  images?: ImageVariant[],
  title?: string,
  prompt?: string,
) {
  return fetchJson<{ order_id: string; status: string; amount: string; currency: string }>("/api/ai/order", {
    price,
    design_spec,
    images,
    title,
    prompt,
  });
}
