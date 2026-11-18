# Architecture and data model

Status: **Approved November 17, 2026** · November 17, 2026

## Recommended approach
A Python Django application with server-rendered HTML and small progressive JavaScript enhancements, backed by PostgreSQL. This keeps authentication, permissions, forms, administrative workflows, and future Python-based pylinac integration in one application. Use the same database engine locally and internally to avoid a later SQLite migration and to support concurrent editors. Framework versions, installation method, and deployment tooling will be verified when implementation is approved.

Use a custom user-facing workspace for QA and configuration. Framework administration may support setup but must not bypass audit and lock rules. Browser → Django application/services → PostgreSQL. No image worker, DICOM receiver, or separate frontend service is required initially.

The user approved this stack for the prototype. The local Windows runtime is configured; the eventual internal server environment remains to be confirmed.

## Domain model
| Entity | Purpose and key relationships |
|---|---|
| Site | Organization location; owns machines and instrument inventory. |
| User / SiteMembership | Account, administrator role, explicit site scope; membership rules pending. |
| Machine / MachineAssignment | Machine identity and the users authorized to work on it. |
| Energy / MachineEnergyVersion | Stable energy identity, beam type/mode, nominal energy, active/decommissioned state and effective history. |
| GoldenTemplate / TemplateVersion | Monthly or annual page/section/test definitions and energy applicability. Published versions are immutable. |
| MachineBaseline / BaselineVersion | Machine-specific template copy, reference values, tolerances, energy configuration, and source version provenance. |
| Instrument / CalibrationVersion | Site inventory, type, serial/model, calibration dates and typed coefficients with units and provenance. |
| QASession | Machine, frequency, reporting period, creator, state, revision, starting configuration snapshots and version references. Multiple sessions per period are allowed. |
| SectionProgress / Measurement | Per-task measurement time, contributor, completion state, typed inputs, units, comments, and edit revision. |
| CalculatedResult | Derived value/status with calculation version and input provenance, linked to session/test/energy. |
| ReviewEvent / LockedRevision | Reviewer/locker, timestamp, unlock reason and preserved report/input/result snapshot for each lock cycle. |
| AuditEvent | Append-only actor, UTC time, operation, target, before/after values, and required reason; committed with the mutation. |

Stable test and energy identifiers must survive label changes and retirement. Use relational identifiers and constraints for ownership and versions; structured JSON may store immutable form schemas and typed snapshots, with schema validation. Avoid an untyped spreadsheet-cell database.

## Calculation design
Translate reviewed formulas into explicit, named Python calculations; do not execute arbitrary Excel expressions or use `eval`. Maintain a source sheet/cell-to-test mapping and versioned definitions for units, rounding, thresholds, and prerequisites. Recompute authoritative results on the server and save their provenance. Cross-page inputs are explicit dependencies; recalculation must invalidate affected results when inputs change.

Distinguish blank from zero, missing from not applicable, and failed prerequisites from valid results. No default PASS for missing measurements. Test source cases and independently agreed edge cases before approving each calculation family. The workbooks contain legacy and potentially inconsistent logic; agreement on intended behavior precedes translation.

## Versioning and editing
- One assigned primary editor owns each prototype session. Other assigned users can read it. Named participants do not gain access; the optional second sign-off records a name, not an independently authenticated electronic signature.
- Creating a session freezes its baseline, template/calculation versions, energy list, and initial instrument/calibration selections. Later configuration changes affect new sessions only.
- Each worksheet can explicitly select instruments/ranges and a QA date. Changes are audited with a session revision check; changing an existing measured worksheet requires an explicit reset of its measurements/results/completion. Other worksheets retain their selections.
- Save small units of work using optimistic revision checks. Stale saves return a conflict instead of silently replacing another browser tab's changes. Use transactions and row locks for review/lock/unlock transitions.
- Recalculate and check completion against the same consistent session revision before locking.
- Proposed states: Draft → In progress → Locked → Reopened → Locked. Locking permissions and handling of failed/incomplete sections remain product decisions.
- Unlocking preserves the previous locked revision; corrections form a new editable revision and require a fresh review/lock.

## Access, integrity, and operations
Apply authentication, machine assignment, site scope, and record-state checks to every server operation, including reports and configuration changes. Use established password hashing, secure sessions, CSRF protection, and reset mechanisms. Initial password reset is administrator mediated; never recover or display existing passwords.

Audit application mutations in the same database transaction. Application accounts cannot update/delete audit history. Database-owner access remains an operational trust boundary, not an absolute immutability guarantee. Retire accounts and referenced configuration instead of hard-deleting historical identities.

Local testing binds to loopback. Internal deployment requires approved TLS, host configuration, secrets management, access controls, and backup scheduling. Back up PostgreSQL and any future uploaded files consistently; test restoration. Retention and destination are pending user decisions. Exclude secrets, local databases, backups, and generated session data from Git.

## Later extensions
Add an isolated background job path for DICOM/pylinac after its own requirements and validation. Store image provenance, analysis parameters, and package versions with results. Add trends/comparison using stable test/energy identifiers. Add enterprise sign-in through the organization's supported identity mechanism after IT review; the specific Active Directory integration is undecided.

## Instrument design
Chamber coefficient schema 3 identifies N_D,W_60 explicitly with fixed cGy/nC units for new versions. Previously recorded P_elec/nC/reading versions retain their original metadata and r_cav in cm. Schema 2 remains readable with its original labels/units and unknown radius. New calibration versions and worksheet snapshots retain the full parameter set; no historical conversion or formula change occurs.

Instrument holds site, category, identity, active/retired status and an optimistic edit revision. CalibrationVersion adds a nullable due date for migration compatibility and a structured versioned coefficient schema: one chamber factor/unit or up to four electrometer ranges with stable slot keys, mode, label, factor and units. New/edited records require complete dates and factors; legacy records remain visible without fabricated calibration data.

QASession stores an actual QA date separate from the normalized reporting period. SectionEntry stores its own instrument snapshots and QA date; the initial session selection supplies defaults until saved. Saving measurements freezes the selection and uses the measured timestamp’s local date for calibration warnings. QA snapshots retain selected calibration metadata. Warnings use a calendar-month threshold with the day clamped to the preceding month's last day, inclusive through the due date. Retirement blocks new inventory selection but does not erase stored QA snapshots. Site membership is checked before returning inventory or validating choices. Inventory changes and audit entries commit together.

## Directory design
AssignmentChangeRequest stores the target user, requested baseline and desired site/linac IDs, status, requester, reviewer and timestamps. A conditional unique constraint permits at most one pending request per user. Profile edits and assignment submissions share the existing account revision guard. Approval is an administrator-only transactional operation that revalidates active objects and the original effective assignments before updating memberships; it cannot silently overwrite intervening assignments. Archived assignments remain preserved for historical QA access.

Database triggers prevent deleting assignment requests, modifying their submitted payload, or changing a resolved decision. New selections create a new request rather than rewriting request history. A stale request can be resubmitted against the current assignment state, even if the desired selections are unchanged. Decision status and reviewer notes are visible to the requester.

The directory adds soft-deletion flags and edit revisions on Site/Machine, plus a related user directory-state row with deletion and edit revision. Account termination uses Django's `is_active`; role changes use `is_superuser`/`is_staff`. All directory mutations execute in audited transactions with server-side permissions and stale-form detection. Deleting directory entities preserves foreign keys and prior QA. Historical session access remains assignment-based, while deleted sites/linacs reject new sessions and configuration mutations.

## Implemented increment
Django 5.2.19, psycopg 3.3.9, and project-local PostgreSQL 17.12 run on Windows. Energy definitions and derived results currently live in validated configuration/entry JSON, rather than separate Energy and CalculatedResult tables. Site membership uses a many-to-many relation. Baseline versions reference immutable golden-template rows. Monthly output results are persisted with their calculation version when saving, so later code changes do not silently reinterpret recorded results.

PostgreSQL triggers reject updates/deletes to audit events, locked revisions, baseline versions, calibration versions, and golden-template versions. The database owner remains a trust boundary. Source mapping and unresolved rules are in [docs/WORKBOOK_REVIEW.md](docs/WORKBOOK_REVIEW.md). See [README.md](README.md) for implemented coverage and local operation.
