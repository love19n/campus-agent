export interface AdminStats {
  sessionsToday: number;
  firstTokenMs: number;
  transferRate: number;
  selfServiceRate: number;
  activeTenants: number;
}

export async function fetchAdminStats(): Promise<AdminStats> {
  return {
    sessionsToday: 51280,
    firstTokenMs: 1180,
    transferRate: 0.19,
    selfServiceRate: 0.82,
    activeTenants: 26,
  };
}