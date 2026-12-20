import { useState, useEffect } from 'react';
import { PackageSite, PackageHistory } from '../types/package';

/** TwinCAT/BSD major releases with package data in data/<release>/, newest first. */
export const RELEASES = ['15', '14'] as const;
export type Release = (typeof RELEASES)[number];
export const DEFAULT_RELEASE: Release = RELEASES[0];

interface UsePackageDataResult {
  packageSite: PackageSite | null;
  packageHistory: PackageHistory | null;
  loading: boolean;
  error: string | null;
}

export function usePackageData(release: Release = DEFAULT_RELEASE): UsePackageDataResult {
  const [packageSite, setPackageSite] = useState<PackageSite | null>(null);
  const [packageHistory, setPackageHistory] = useState<PackageHistory | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchData() {
      setLoading(true);
      setError(null);
      setPackageSite(null);
      setPackageHistory(null);

      try {
        const baseUrl = import.meta.env.DEV
          ? '..'
          : 'https://raw.githubusercontent.com/philippleidig/twincatbsd-package-repository-history/main';
        const dataUrl = `${baseUrl}/data/${release}`;

        const [siteResponse, historyResponse] = await Promise.all([
          fetch(`${dataUrl}/packagesite.json`),
          fetch(`${dataUrl}/packagehistory.json`),
        ]);

        if (!siteResponse.ok) {
          throw new Error(`Failed to fetch packagesite.json: ${siteResponse.status}`);
        }
        if (!historyResponse.ok) {
          throw new Error(`Failed to fetch packagehistory.json: ${historyResponse.status}`);
        }

        const [siteData, historyData] = await Promise.all([
          siteResponse.json(),
          historyResponse.json(),
        ]);

        if (cancelled) return;
        setPackageSite(siteData);
        setPackageHistory(historyData);
      } catch (err) {
        if (cancelled) return;
        setError(err instanceof Error ? err.message : 'Unknown error');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    fetchData();
    return () => {
      cancelled = true;
    };
  }, [release]);

  return { packageSite, packageHistory, loading, error };
}
