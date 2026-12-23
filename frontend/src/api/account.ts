import { send } from "./client";

export type User = { name: string; email: string; calendar_granted: boolean };

export type Profile = {
  kind: "student" | "employee" | "both";
  work_days: number[];
  work_start: string | null;
  work_end: string | null;
  sleep_hours: number;
  ready_hours: number;
  travel_hours: number;
  timezone: string;
};

/** The signed-in user, or null when there is no session. */
export async function fetchMe(): Promise<User | null> {
  const response = await fetch("/v1/me");
  if (response.status === 401) return null;
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return response.json();
}

export const signOut = () => send<void>("POST", "/auth/logout");
export const getProfile = () => send<Profile | null>("GET", "/v1/profile");
export const saveProfile = (profile: Profile) => send<Profile>("PUT", "/v1/profile", profile);
