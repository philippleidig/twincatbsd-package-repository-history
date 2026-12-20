import { useState, useEffect } from 'react';
import { PackageSite, PackageHistory, PublishedDates } from '../types/package';
import { Dataset } from '../data/datasets';

interface UsePackageDataResult {
  packageSite: PackageSite | null;
  packageHistory: PackageHistory | null;
  /** Only for datasets with a publishedPath (RT Linux). */
  published: PublishedDates | null;
  loading: boolean;
  error: string | null;
}

async function fetchJson<T>(url: string, name: string): Promise<T> {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Failed to fetch ${name}: ${response.status}`);
  }
  return response.json();
}

export function usePackageData(dataset: Dataset): UsePackageDataResult {
  const [packageSite, setPackageSite] = useState<PackageSite | null>(null);
  const [packageHistory, setPackageHistory] = useState<PackageHistory | null>(null);
  const [published, setPublished] = useState<PublishedDates | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchData() {
      setLoading(true);
      setError(null);
      setPackageSite(null);
      setPackageHistory(null);
      setPublished(null);

      try {
        const baseUrl = import.meta.env.DEV
          ? '..'
          : 'https://raw.githubusercontent.com/philippleidig/twincatbsd-package-repository-history/main';
        const dataUrl = `${baseUrl}/data`;

        const [siteData, historyData, publishedData] = await Promise.all([
          fetchJson<PackageSite>(`${dataUrl}/${dataset.path}/packagesite.json`, 'packagesite.json'),
          fetchJson<PackageHistory>(`${dataUrl}/${dataset.path}/packagehistory.json`, 'packagehistory.json'),
          dataset.publishedPath
            ? fetchJson<PublishedDates>(`${dataUrl}/${dataset.publishedPath}`, 'published.json')
            : Promise.resolve(null),
        ]);

        if (cancelled) return;
        setPackageSite(siteData);
        setPackageHistory(historyData);
        setPublished(publishedData);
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
  }, [dataset]);

  return { packageSite, packageHistory, published, loading, error };
}
