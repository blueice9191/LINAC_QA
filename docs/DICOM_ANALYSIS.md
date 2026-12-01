# DICOM analysis in QA

Authorized November 25, 2026. The earlier [standalone assessment](DICOM_PILOT.md) remains the reference case. PRD owns permissions/scope; ARCHITECTURE owns persistence/integrity.

## Use

1. Open a QA card's **DICOM Analysis** as its primary editor or an administrator.
2. Choose one image directory. The Windows picker starts at the linac's configured DICOM location, otherwise AllSites. An existing configured directory can be used directly. All subfolders are included.
3. Review MLC, MV, kV, light/radiation and CBCT selections; click **OK - Analyze DICOM**. Choices persist for this linac, across users, without changing its Setting identity. Concurrent stale edits are rejected. A linac without a supported MLC identity requires an explicit choice.
4. Progress updates while the isolated process runs. A new PDF is saved next to QA.xlsx and opens on this hosting computer. Manual **Open PDF** / **Download PDF** remain available. Leaving the page does not cancel the worker; return for status/results. With JavaScript disabled, use Refresh status and explicit Open.

Each invocation keeps a distinct `DICOM_Report_<job UUID>.pdf` plus `DICOM_<job UUID>/` containing source hashes/paths, effective parameters, JSON results, diagnostic overlays, worker configuration and status. No workbook cells or raw DICOM files are modified/copied. The PDF is integrity-checked before opening/downloading.

## Equipment and classification

Selections dispatch to the corresponding PyLinac classes in `qa/dicom_options.py`. Defaults: Setting's supported MLC (Millennium120, HD120, Agility160 or Synergy80), Standard Imaging/Pips Pro QC-3, QC-kV, FC-2 and CatPhan604. All requested alternatives are selectable. Other light/radiation is explicitly unsupported.

Image classification is conservative, based on acquisition labels and CT series UID, not arbitrary filesystem order or lowest measured error. Recognized labels include `PICKET`/`PF`/`MLC...G0`, `DRGS`, `DRMLC`/`VMAT..._ST`, `FS-`/`FLATNESS`/`SYMMETRY`, `10x10Jaw`/`10x10MLC`/`15x15Jaw`, `KV-` and `MV-`. One open/modulated VMAT pair is required in its acquisition/folder/beam group; larger groups are reported ambiguous. Each CT series is analyzed separately. Unclassified images and missing tests are listed rather than guessed. New naming conventions require a reviewed classifier update.

Rotational PF is optional. Static/rotational repeats remain separate. No summed static images are substituted for an integrated arc. Phantom selection does not establish correct setup: review ROI overlays, acquisition geometry and warnings.

## Runtime and safeguards

Worker: `.runtime/pylinac-py313/Scripts/python.exe`, PyLinac 3.50.0 / Python3.13.7, separate from website `.venv`. Recreate using Python3.13 venv + `pip install pylinac==3.50.0 reportlab`; exact assessed versions are in local pilot `requirements-lock.txt`. No runtime downloads are performed. `DICOM_PYTHON` Django setting may override the interpreter for deployment.

One active job per linac, 15-minute worker watchdog (16-minute stale-job recovery), at most 5,000 files / 5 GB total / 128 MB per file. Linked/junction inputs are rejected. Source hashes are rechecked before release. Individual analysis errors still yield a review report; scan/runtime failures remain failed jobs. Report JSON preserves full warnings, including dependency deprecations and unavailable MTF values.

Active analysis blocks QA deletion/book rename/delete. Completed results derive paths from the current QA location and move with book rename. Confirmed QA deletion journals the managed DICOM folder/PDF and cascades job rows; new jobs invalidate a previous deletion confirmation. Book deletion includes the whole folder tree under its existing confirmation rules. Combined backup/restore includes artifacts and verifies PDF hashes; running jobs must finish before backup.

## Verification and limits

- Two synthetic-account browser invocations on the supplied example each computed 20 jobs from 109 image inputs (21 planar + 88 CT). The RTSTRUCT is not an image-analysis input. All 110 original file hashes remain unchanged.
- 4,065 numerical values matched standalone pilot outputs within relative/absolute 1e-9. Real sample models: Millennium120, CatPhan604, QC-3, QC kV-1, FC-2. Other supported classes were verified for dispatch; representative HD/alternative phantom acquisitions remain unvalidated.
- Missing rotational PF and Other light/radiation behavior verified without inventing results. Known non-monotonic first-kV MTF is flagged; null out-of-range MTF remains unavailable. PF/VMAT thresholds are reference-script settings; imaging thresholds are library defaults, not clinical acceptance criteria.
- PF combined pair-center residuals, FC-2 BB-center coincidence and EPID intensity profiles do not establish independent leaf-bank accuracy, full light-edge congruence or water-tank dose validation.
- Browser configuration/progress, automatic local PDF Open audit, desktop/mobile layout and a rendered 22-page sample PDF verified. Current local Windows/loopback restrictions remain; remote/SharePoint integration and clinical commissioning require separate work.

Primary API reference: [PyLinac planar imaging](https://pylinac.readthedocs.io/en/latest/planar_imaging.html). Current latest docs show 3.51.0; implementation signatures/classes were checked against installed 3.50.0.

- 104 Django tests passed (defaults/scope/CSRF/stale selection, job failure, lifecycle, PDF integrity, new-analysis delete confirmation and journal rollback). Native PDF locks refused deletion without data loss; closing only the synthetic reports allowed successful cleanup. Synthetic QA/artifacts purged and fixtures retired with audit history.
- Combined restore with both real sample reports: 34 tables/112 files. Final after cleanup: 34 tables/59 files, backup `20261126T034304Z-07270a`. No pending migrations. Source hashes unchanged.

## November 30 — Agility / Synergy geometry extension
Setting choices now insert Agility 160 MLC and Synergy 80 MLC between HD120 and Dual-Stack; both are supported DICOM selections. Dispatch is explicit: agility160 → PyLinac MLC.AGILITY (80 opposing leaf pairs at 5 mm), synergy80 → MLC.MLCI (40 opposing pairs at 10 mm). Widths are at isocenter. Both static and integrated rotational PF use the same selected arrangement; unsupported types never fall back to Millennium. Existing shared per-linac overrides, permissions and reference-script tolerances remain unchanged.

Definitions verified against installed PyLinac 3.50.0 and [official source](https://pylinac.readthedocs.io/en/latest/_modules/pylinac/picketfence.html#MLC). Synthetic 400-mm fields with seven pickets analyzed all 80/40 pairs. Full worker processed one static and one rotational synthetic image per model (four computed results total), generated PDFs showing the selected configuration and retained exact source hashes. Evidence stays local under .runtime/mlc-verification. No real Agility/Synergy acquisition was supplied or clinically validated; representative Elekta image geometry, naming/setup and results still require commissioning review.

162 Django tests passed, including choice order, form acceptance, identity defaults and shared DICOM configuration persistence. Migration 0039 is additive choices only; no existing machine values changed. Live Add Linac/DICOM option checks and paired restoration after migration passed (36 tables/221 managed files); a paired pre-migration backup was also verified. Synthetic PDF cover reviewed.
