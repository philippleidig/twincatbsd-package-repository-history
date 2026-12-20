/**
 * The package repositories the browser can show. TwinCAT/BSD and Beckhoff RT Linux
 * are separate products with separate data folders (data/tcbsd/…, data/rtlinux/…);
 * they only share the package schema the fetch scripts write.
 */
export type Product = 'tcbsd' | 'rtlinux';

export interface Dataset {
  id: string;
  product: Product;
  /** Full name, e.g. in the repository selector. */
  label: string;
  /** Short name for the phone header. */
  shortLabel: string;
  /** Folder below data/ holding packagesite.json and packagehistory.json. */
  path: string;
  /** Optional file below data/ with the pool date of every package version. */
  publishedPath?: string;
  /** What one entry of packagehistory.json is called. */
  buildLabel: 'Build' | 'Snapshot';
  /** Whether a packages.log of this product can be checked (TwinCAT/BSD `pkg info` format). */
  supportsPackageLog: boolean;
  /** No longer fetched; kept as an archive. */
  archived?: boolean;
}

export const PRODUCTS: { id: Product; label: string }[] = [
  { id: 'tcbsd', label: 'TwinCAT/BSD' },
  { id: 'rtlinux', label: 'Beckhoff RT Linux' },
];

export const DATASETS: Dataset[] = [
  {
    id: 'tcbsd-15',
    product: 'tcbsd',
    label: 'TwinCAT/BSD 15',
    shortLabel: 'BSD 15',
    path: 'tcbsd/15',
    buildLabel: 'Build',
    supportsPackageLog: true,
  },
  {
    id: 'tcbsd-14',
    product: 'tcbsd',
    label: 'TwinCAT/BSD 14 (archive)',
    shortLabel: 'BSD 14',
    path: 'tcbsd/14',
    buildLabel: 'Build',
    supportsPackageLog: true,
    archived: true,
  },
  {
    id: 'rtlinux-trixie-amd64',
    product: 'rtlinux',
    label: 'RT Linux trixie (amd64)',
    shortLabel: 'RTL amd64',
    path: 'rtlinux/trixie/amd64',
    publishedPath: 'rtlinux/published.json',
    buildLabel: 'Snapshot',
    supportsPackageLog: false,
  },
  {
    id: 'rtlinux-trixie-arm64',
    product: 'rtlinux',
    label: 'RT Linux trixie (arm64)',
    shortLabel: 'RTL arm64',
    path: 'rtlinux/trixie/arm64',
    publishedPath: 'rtlinux/published.json',
    buildLabel: 'Snapshot',
    supportsPackageLog: false,
  },
];

export const DEFAULT_DATASET = DATASETS[0];

export function findDataset(id: string | null | undefined): Dataset | undefined {
  return DATASETS.find(dataset => dataset.id === id);
}
