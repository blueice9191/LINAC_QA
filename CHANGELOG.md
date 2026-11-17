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
