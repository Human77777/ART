const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export async function analyzeResume({ resumeFile, jobDescription, language }) {
  const formData = new FormData();
  formData.append('resume_file', resumeFile);
  formData.append('job_description', jobDescription);
  formData.append('language', language);

  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: 'POST',
    body: formData,
  });

  return parseResponse(response);
}

export async function getHistory() {
  const response = await fetch(`${API_BASE_URL}/api/history`);
  return parseResponse(response);
}

export async function getHistoryDetail(id) {
  const response = await fetch(`${API_BASE_URL}/api/history/${id}`);
  return parseResponse(response);
}

async function parseResponse(response) {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || 'Request failed');
  }
  return data;
}
