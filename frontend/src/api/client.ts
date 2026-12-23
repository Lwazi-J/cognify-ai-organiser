export class ApiError extends Error {
  constructor(message: string, readonly status?: number) {
    super(message);
  }
}

export async function send<T>(method: string, url: string, body?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, {
      method,
      // A form sets its own content type, including the boundary between its parts.
      headers: { "X-Cognify": "1", ...(body && !(body instanceof FormData) ? { "Content-Type": "application/json" } : {}) },
      body: body instanceof FormData ? body : body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError("Cognify cannot be reached. Check that the server is running.");
  }
  if (response.status === 401 && url !== "/v1/me") window.location.assign("/");
  if (!response.ok) {
    const error = (await response.json().catch(() => null))?.error;
    throw new ApiError(error?.message ?? `Request failed: ${response.status}`, response.status);
  }
  return response.status === 204 ? (undefined as T) : response.json();
}
