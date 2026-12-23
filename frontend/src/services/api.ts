const API_BASE = "http://localhost:8000";

export interface DetectionResult {
  task_id: string;

  modality: string;
  filename?: string;
  prediction: "REAL" | "FAKE";
  confidence: number;
  blockchain_hash?: string;
  timestamp: string;
}

export const detectMedia = async (
  file: File,
  modality: string,
): Promise<DetectionResult> => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE}/api/detect?modality=${modality}`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Detection failed");
  }

  return response.json();
};

export const detectText = async (text: string): Promise<DetectionResult> => {
  const response = await fetch(
    `${API_BASE}/api/detect?modality=text&text=${encodeURIComponent(text)}`,
    {
      method: "POST",
    },
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Detection failed");
  }

  return response.json();
};

export const checkHealth = async (): Promise<boolean> => {
  try {
    const response = await fetch(`${API_BASE}/api/health`);
    return response.ok;
  } catch {
    return false;
  }
};
