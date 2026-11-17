# Changelog and decisions

## November 17, 2026 — initial documentation drafts
- Created AGENTS.md, PRD.md, ARCHITECTURE.md, PLAN.md, TASKS.md, and this decision record. Requirements, architecture, and roadmap remain pending explicit approval. No application implementation started.
- Established first scope: monthly/annual spreadsheet-based QA, local accounts, assigned machines, shared sessions, versioned configurations, audited corrections, and printable web reports.
- Confirmed performers may lock; administrators may unlock for errors, with changes documented. Proposed required unlock reasons and preserved locked revisions are included for review.
- Confirmed users can modify assigned-machine baselines, decommission energies, and manage their site's instruments/calibrations. Configuration changes apply only to new sessions.
- Selected baseline-comparison monthly output and scanning energy measurement as the starting methods; exact scanning worksheet/ranges still need confirmation. Every active energy must be checked monthly.
- Deferred image analysis/DICOM, trends, machine comparisons, PDF export, enterprise sign-in, and self-service password recovery.
- Inspected source workbooks unchanged: monthly 19 worksheets/906 formulas; annual 21 worksheets/902 formulas. Identified alternate methods, cross-page dependencies, external references, saved calculation errors, and rule discrepancies requiring review.
- Proposed Django, PostgreSQL, and server-rendered pages; this is a design recommendation, not an approved stack.

## November 17, 2026 — approval and prototype simplification
- User explicitly approved requirements, architecture, and plan and authorized prototype implementation.
- Latest scope replaces simultaneous collaboration with one assigned primary editor, named participants, and optional second sign-off. Participant names alone are not verified electronic signatures.

## November 17, 2026 — foundation checkpoint
- Added project-local PostgreSQL 17 and Django 5.2 runtime, initial schema and server-side workflow services.
- Four tests pass for output calculations and record integrity. UI and full worksheet coverage remain outstanding.

## November 17, 2026 — first interactive slice
- Added authenticated server-rendered screens, local sample setup, monthly safety/output entry, save/resume and preliminary printable reports.
- Added baseline/energy version editing, site instrument calibration editing, golden-template versions, account resets and assignments.
- Seven tests pass; active-energy monthly output entry/save verified in a real browser. Other worksheet pages remain explicitly planned, with full locking blocked.
- Design uses the achromatic ledger direction, seed 312662842, blue-grey meter ground, locally hosted Geist and an accelerator crosshair mark. No redraws.
