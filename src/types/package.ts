export interface PackageDependency {
  origin: string;
  version: string;
}

export interface Package {
  name: string;
  origin: string;
  version: string;
  comment: string;
  maintainer: string;
  www: string;
  abi: string;
  arch: string;
  prefix: string;
  sum: string;
  flatsize: number;
  path: string;
  repopath: string;
  licenselogic: string;
  licenses: string[];
  pkgsize: number;
  desc: string;
  deps?: Record<string, PackageDependency>;
  categories: string[];
  shlibs_required?: string[];
  shlibs_provided?: string[];
  annotations?: Record<string, string>;
}

export interface PackageSite {
  [packageName: string]: Package;
}

export interface BuildInfo {
  release_date: string;
  /** TwinCAT/BSD */
  freebsd_version?: string;
  /** RT Linux: Debian distribution and suite */
  os_version?: string;
  /** RT Linux: exact Date of the suite's InRelease file */
  release_timestamp?: string;
  packages_count: string | number;
  update_date: string;
}

export interface PackageVersions {
  versions: Record<string, string>;
}

/** RT Linux: package name -> version -> date its .deb file appeared in the pool. */
export type PublishedDates = Record<string, Record<string, string>>;

export interface PackageHistory {
  builds: Record<string, BuildInfo>;
  packages: Record<string, PackageVersions>;
}

export interface DependencyNode {
  name: string;
  version: string;
  children: DependencyNode[];
  isCircular?: boolean;
}

export interface ParsedPackage {
  name: string;
  version: string;
  description: string;
}

export type PackageCheckStatus = 'match' | 'mismatch' | 'not_found';

export interface PackageCheckResult {
  name: string;
  installedVersion: string;
  expectedVersion: string | null;
  status: PackageCheckStatus;
  description: string;
}

export interface ImpactDependent {
  name: string;
  versionA: string | null;
  versionB: string | null;
  changed: boolean;
  direct: boolean;
}

export interface ImpactResult {
  packageName: string;
  versionA: string | null;
  versionB: string | null;
  changed: boolean;
  directDependents: ImpactDependent[];
  transitiveDependents: ImpactDependent[];
  transitiveCount: number;
}

export type BuildCompareStatus = 'added' | 'deleted' | 'modified';

export interface BuildCompareResult {
  name: string;
  status: BuildCompareStatus;
  versionA: string | null;
  versionB: string | null;
}
