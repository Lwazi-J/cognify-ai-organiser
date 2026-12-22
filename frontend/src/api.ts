export type User = { name: string; email: string; calendar_granted: boolean };

/** The signed-in user, or null when there is no session. */
export async function fetchMe(): Promise<User | null> {
  const response = await fetch("/v1/me");
  if (response.status === 401) return null;
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return response.json();
}

export async function signOut(): Promise<void> {
  const response = await fetch("/auth/logout", { method: "POST", headers: { "X-Cognify": "1" } });
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
}
