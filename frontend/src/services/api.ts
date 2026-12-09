const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const api = {
  async get(endpoint: string, initData: string) {
    const res = await fetch(`${API_URL}${endpoint}`, {
      headers: { 'X-TG-INIT-DATA': initData }
    });
    return res.json();
  },
  async post(endpoint: string, body: any, initData: string) {
    const res = await fetch(`${API_URL}${endpoint}`, {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json',
        'X-TG-INIT-DATA': initData 
      },
      body: JSON.stringify(body)
    });
    return res.json();
  }
};
