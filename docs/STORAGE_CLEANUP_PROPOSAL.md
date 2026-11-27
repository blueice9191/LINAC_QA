# Storage cleanup proposal

Status: approved November 27, 2026. Implemented, verified and applied.

## Findings

| Folder under AllSites | Files | Directly referenced files |
|---|---:|---:|
| _History | 25 | 25 |
| DICOM Verification 931f81b9 | 1 | 1 |
| Import verification 04bcb4 | 1 | 1 |
| Monthly workbook browser trial | 4 | 4 |
| preparations | 4 | 4 |
| Template verification site | 3 | 3 |
| GoldenTemplates | 17 | 17 |

GoldenTemplates currently contains 17 version files: two active golden templates (Annual golden template and TB_Monthly), and 15 deleted golden templates. Deleted templates remain soft-deleted database records; their bytes were retained for lineage and exact history. This retention explains the clutter. Some deleted templates have inherited descendants.

The four named verification-site folders belong to retired sites/linacs. preparations and _History contain retained source/prepared/version evidence; they are not temporary caches.

## Proposed behavior

- Keep only the latest version of each non-deleted golden template in AllSites/GoldenTemplates. New confirmed golden deletion immediately removes its files from that active folder by archiving them; it must not break inherited linac templates or saved sources.
- Use a separate project-local Archive folder (D:/Codex_Projects/QA_Platform/Archive) for retained historical/preparation evidence and retired verification workspaces. AllSites remains the current operational workspace. Do not simply move folders without updating and verifying database references.
- Add an administrator-only Clean Up Temporary Files action on Setting. First show a categorized preview: archiveable deleted/superseded templates and retired verification files, genuinely unreferenced temporary files, and protected active files. Require confirmation of the displayed plan; recheck references, hashes, file locks and active jobs before applying it.
- Archive referenced evidence rather than erase it. Permanently remove only proven disposable, unreferenced files under approved managed paths. Do not select files merely because their names contain verification, trial, temporary, or fixture.
- Use an audited, rollback-safe database/file operation. Preserve original bytes and lineage, reject stale previews and unsafe paths, include both operational and archive roots in paired backups and verify restoration.

## Acceptance and rollout

1. Approve the archive location and retention behavior in this proposal and linked PRD/ARCHITECTURE/PLAN sections.
2. Build reference-aware preview and tested archive/path resolution with guarded storage migration and paired rollback backup.
3. Update golden delete/replacement behavior and add admin-only preview/confirmation UI.
4. Verify historical reads, inherited copies, reports, preparation access, authorization, locks, rollback and paired restore; then clean the listed locations using the reviewed plan.

Permanent deletion of referenced history is not included. It would require a separate explicit decision about all affected historical records and inherited dependencies.

## Implemented storage mechanism
Archive publication copies and verifies bytes first. Immutable ArchivedStorageFile aliases preserve the logical database paths; retired workspace aliases also resolve directories and DICOM descendants. Historical source rows and template hashes are not rewritten. Original operational copies are removed only after the mapping commits. A crash before commit leaves the original available; a committed copy that cannot be removed remains a visible pending cleanup item for retry. Unknown files outside the explicitly approved retired workspaces remain protected.

New _History and preparations files route directly to Archive. Alternate configured storage roots use an isolated .archive subfolder unless WORKBOOK_ARCHIVE_ROOT is specified. Production defaults to the project-level Archive folder; archive paths are excluded from Git. Paired file archives now use explicit AllSites/ and Archive/ members and preserve both roots, hashes and modification times. Restore both roots together with the matching database; do not reverse schema migrations alone after archive publication.

Disposable cleanup is limited to unreferenced platform .writing files older than 24 hours in GoldenTemplates or LinacTemplates. Open files, symlinks/junctions, stale previews and running DICOM jobs prevent unsafe cleanup. Excel owner files and unknown files are not automatically erased.

## Applied result and verification
- Archived 53 files; zero disposable temporary files were present. AllSites no longer contains _History, preparations, or any of the four user-identified verification folders. GoldenTemplates now contains only Annual golden template_T2_v0001.xlsx and TB_Monthly_T35_v0001.xlsx. Active linac templates and logo files remain in AllSites.
- Verified all 56 retained template/source/revision hashes after relocation. Immutable source/version rows remain unchanged; new immutable file/workspace aliases preserve reads. Existing QA in the retired browser-trial workspace and its folders were retained.
- 127 regression tests passed; dedicated cleanup tests cover permissions/CSRF, stale previews, locks, immutable location metadata, byte preservation/inherited sources, golden deletion/replacement, rollback, unknown-file protection and retired QA folder resolution/deletion. Final focused tests also verify the stricter platform _T<id>_v<revision>.writing filename pattern.
- Administrator browser preview, confirmation and zero-candidate result verified; desktop and 390px mobile preview had no page overflow. Screenshots remain local under output/playwright/cleanup-*.
- Paired rollback backup before schema changes: 20261127T222802Z-bd4853 (35 tables/65 files). New-schema pre-cleanup backup: 20261127T223727Z-3870c4 (36 tables/65 files). Post-cleanup two-root backup: 20261127T224129Z-623d98 (36 tables/65 files). All database digests, file hashes and modification times restored successfully in isolation.
- Archive and backups remain local and ignored by Git. No GitHub push was requested. Interrupted-copy leftovers and committed original-removal failures preserve evidence; rerun the administrator preview after closing files. A failed physical temporary deletion remains in its deletion journal and must not be treated as erasure.
