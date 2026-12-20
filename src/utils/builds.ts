import { BuildInfo } from '../types/package';

/**
 * Newest first. Works for TwinCAT/BSD build numbers ("424695") and for
 * RT Linux snapshot dates ("2026-12-07", "2026-12-07.2").
 */
export function compareBuildIdsDesc(a: string, b: string): number {
  return b.localeCompare(a, undefined, { numeric: true });
}

export function sortBuildIds(ids: string[]): string[] {
  return [...ids].sort(compareBuildIdsDesc);
}

export function sortBuilds(builds: Record<string, BuildInfo>): [string, BuildInfo][] {
  return Object.entries(builds).sort(([a], [b]) => compareBuildIdsDesc(a, b));
}

/** "424695 (2026-10-13)"; a snapshot named after its date is not repeated. */
export function formatBuild(buildId: string, info: BuildInfo | undefined): string {
  if (!info || info.release_date === buildId) return buildId;
  return `${buildId} (${info.release_date})`;
}

/** FreeBSD version of a TwinCAT/BSD build or the Debian suite of an RT Linux snapshot. */
export function osVersion(info: BuildInfo | undefined): string {
  return info?.os_version ?? info?.freebsd_version ?? '';
}
