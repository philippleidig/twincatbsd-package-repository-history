<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="public/images/twincatbsd-dark.svg">
  <img src="public/images/twincatbsd.svg" alt="TwinCAT/BSD" width="280">
</picture>

# TwinCAT/BSD - Package History

### [🔎 Open the Package Browser](https://philippleidig.github.io/twincatbsd-package-repository-history/)

Browse every package of the TwinCAT/BSD repository, compare builds, inspect dependencies and analyse the impact of an update — directly in your browser.

</div>

## Development

The package browser is a React + Vite application. [pnpm](https://pnpm.io/) is the package manager for this repository — `pnpm-lock.yaml` is the single source of truth, there is no `package-lock.json`.

```sh
corepack enable            # picks up the pnpm version pinned in package.json
pnpm install               # install dependencies
pnpm dev                   # start the dev server
pnpm build                 # type-check and build into ./docs
pnpm test                  # run the unit and component tests (vitest)
pnpm test:watch            # same, in watch mode
pnpm audit                 # check dependencies for known vulnerabilities
```

### Layouts

The browser ships two layouts driven by `useIsMobile()` (`max-width: 767px`):

- **Desktop** — static package sidebar, horizontal tab strip, dependency graph canvas.
- **Phone** — compact header (branding and build selector only), a bottom navigation that
  carries the tools, bottom sheets for the package list, the open tabs and the menus, and a
  list view instead of the drag-and-drop dependency graph.

The Python script that refreshes the package data (`scripts/fetch_packages.py`) is unaffected and still use `pip install -r requirements.txt`.

## Disclaimer

This is an independent, community-driven project and is **not affiliated with, endorsed by, or sponsored by Beckhoff Automation GmbH & Co. KG**. "TwinCAT" and "TwinCAT/BSD" are registered trademarks of Beckhoff Automation GmbH & Co. KG. All trademarks belong to their respective owners. The use of these names is solely for descriptive and informational purposes and does not imply any association with or endorsement by the trademark holder.

## Builds

The stable repositories of TwinCAT/BSD 14 and 15 are fetched monthly. The data of each release lives in `data/<release>/` (`packagesite.json` with the current catalogue, `packagehistory.json` with the version of every package per build).

### TwinCAT/BSD 14

| Build  | Release Date | FreeBSD Version | Package Count | Update Date |
|--------|--------------|-----------------|---------------|-------------|
| 126815 | 2024-02-06 | 14 | 1495 | 2024-02-10 |
| 144147 | 2024-05-13 | 14 | 1572 | 2024-05-10 |
| 151352 | 2024-07-02 | 14 | 1657 | 2024-07-10 |
| 153968 | 2024-08-06 | 14 | 1667 | 2024-08-10 |
| 155875 | 2024-09-03 | 14 | 1671 | 2024-09-10 |
| 159760 | 2024-09-04 | 14.1-RELEASE-p3 | 1678 | 2024-10-01 |
| 163198 | 2024-09-30 | 14.1-RELEASE-p4 | 1688 | 2024-11-22 |
| 170897 | 2024-11-22 | 14.1-RELEASE-p6 | 1693 | 2024-12-10 |
| 175570 | 2024-12-16 | 14.2-RELEASE-p0 | 1600 | 2025-01-10 |
| 179792 | 2025-01-21 | 14.2-RELEASE-p0 | 1607 | 2025-02-11 |
| 184712 | 2025-02-17 | 14.2-RELEASE-p0 | 1741 | 2025-03-10 |
| 186913 | 2025-02-28 | 14.2-RELEASE-p2 | 1781 | 2025-04-10 |
| 199729 | 2025-04-23 | 14.2-RELEASE-p3 | 1815 | 2025-05-10 |
| 203719 | 2025-05-09 | 14.2-RELEASE-p3 | 1806 | 2025-06-10 |
| 208472 | 2025-05-28 | 14.2-RELEASE-p3 | 1839 | 2025-07-10 |
| 214778 | 2025-07-03 | 14.2-RELEASE-p3 | 1856 | 2025-08-10 |
| 214778 | 2025-07-03 | 14.2-RELEASE-p3 | 1856 | 2025-09-10 |
| 236455 | 2025-09-29 | 14.2-RELEASE-p5 | 1860 | 2025-10-10 |
| 245098 | 2025-10-27 | 14.3-RELEASE-p4 | 1742 | 2025-11-10 |
| 253292 | 2025-11-17 | 14.3-RELEASE-p5 | 1742 | 2025-12-10 |
| 266331 | 2025-12-16 | 14.3-RELEASE-p5 | 1756 | 2026-01-10 |
| 275264 | 2026-01-16 | 14.3-RELEASE-p7 | 1769 | 2026-02-10 |
| 287859 | 2026-02-17 | 14.3-RELEASE-p8 | 1771 | 2026-03-10 |
| 306164 | 2026-03-30 | 14.3-RELEASE-p9 | 1783 | 2026-04-10 |
| 319475 | 2026-04-29 | 14.4-RELEASE-p2 | 1798 | 2026-05-10 |
| 334630 | 2026-05-29 | 14.4-RELEASE-p5 | 1798 | 2026-06-10 |
| 347903 | 2026-05-21 | 14.4-RELEASE-p5 | 1859 | 2026-07-10 |
| 347903 | 2026-05-21 | 14.4-RELEASE-p5 | 1859 | 2026-08-10 |
| 388744 | 2026-05-21 | 14.4-RELEASE-p5 | 1859 | 2026-09-10 |
| 424695 | 2026-10-13 | 14.4-RELEASE-p6 | 1808 | 2026-12-20 |

### TwinCAT/BSD 15

| Build  | Release Date | FreeBSD Version | Package Count | Update Date |
|--------|--------------|-----------------|---------------|-------------|
| 462049 | 2026-11-24 | 15.1-RELEASE-p6 | 1807 | 2026-12-20 |
