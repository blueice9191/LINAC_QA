# Product requirements

Status: **Approved November 17, 2026** · Updated November 17, 2026

## Purpose and users
Provide an English-language web platform for organization-wide linear accelerator monthly and annual QA. Expected scale is about 30 machines and 30–40 staff. Run locally on the user's Windows computer first, with eventual internal web hosting. Data comprises machine measurements and staff details, with no patient information. No fixed deadline or budget was specified.

## First usable version
- Local username/password authentication. Administrators create accounts, reset forgotten passwords, manage users, and assign machines. Users can change their own passwords. Account retirement must preserve attribution.
- Administrators manage versioned monthly and annual golden templates, including adding/removing energies.
- Users copy a golden template to an assigned machine's baseline and customize that baseline. Changes affect only sessions created afterward.
- Regular users may decommission energies on assigned machines without administrator approval. Every active energy must be measured and checked each month; decommissioned energies remain in history.
- Regular users manage their site's ion chambers, electrometers, and calibration information. Instruments and coefficients may differ between sites.
- Users choose an assigned machine, start monthly or annual QA, and navigate worksheet-like pages. Multiple sessions may exist within one month/year.
- Prototype sessions have one primary editor assigned to the machine and responsible for the report. Other participants (including students/residents) are recorded by name; an optional second sign-off is supported. Participant names do not grant access or impersonate authenticated signatures. Work saves/resumes across days with task-level actor and timestamps.
- Reproduce agreed spreadsheet inputs, calculations, units, baselines, and pass/fail rules. Display missing, invalid, not applicable, and failed results distinctly.
- The performer may review and lock a session. An administrator may unlock for correction with a required reason. Preserve who changed what, when, and previous values, including prior locked records.
- Produce an individual, printable web report with measurements, results, configuration versions, contributors, and review/lock information.

## Linac & User directory
The former User page becomes **Linac & User**, available to all signed-in users. Three lists show all active sites on the left, linacs for the selected site in the middle, and the organization user directory on the right. Selection drives the edit/action toolbar above each list. Successful submissions are saved and audited. User forms include text and assignment selections; privilege changes remain separate.

Add User and Edit User include a grouped site/linac picker: all active sites, with each site's active linacs underneath. Existing choices are preselected. Administrators save assignments immediately with account creation/editing. Regular users can edit their own text immediately, but changed site/linac selections create a pending administrator-approval request; their effective access remains unchanged until approval. Administrators can approve or reject requests on Linac & User. Pending selections remain visible to their requester. A newer submission replaces the previous pending request; administrator assignment changes supersede pending requests. Approval rechecks account status, site/linac availability, and whether current assignments still match the request's starting point. All requests and decisions are audited. Selecting a linac requires selecting its parent site; clearing a site clears its linacs in the picker.

| Actions | Administrator | Regular user |
|---|---|---|
| Add / edit / delete site | Yes | No |
| Add linac | Any active site | Own sites only |
| Edit linac text | Any active linac | Assigned linacs only |
| Delete linac | Yes | No |
| Add / terminate / delete user; change admin/regular privilege; assign sites/machines | Yes | No |
| Edit user text / reset password | Any user | Self only; current password required for own password change |
| Submit site/linac assignment changes in Edit User | Immediate for any user | Self only; pending administrator approval |

Termination disables login but keeps the directory row. Deletion removes the row from the active directory while preserving historical references and audit records. Sites with active linacs or instruments cannot be deleted until those dependencies are resolved. Linac deletion prevents new QA/configuration changes; previous QA remains readable to authorized staff. Existing usernames are retained to preserve attribution. Prevent removal of the last active administrator and accidental termination/deletion of one's current administrator account.

New regular-user-created linacs are assigned to their creator within the selected site. No other user gains access automatically. Machine baselines are copied explicitly from golden templates. The right-hand user list remains organization-wide; it marks users assigned to the selected linac without hiding other users.

## Instruments and QA selection
- A dedicated Instruments page groups site inventory into Electrometers and Ion Chambers. Regular users may see and add/edit/delete instruments only at approved assigned sites. Administrators manage all active sites. Site restrictions apply to lists, links, forms and direct requests.
- Each newly configured ion chamber has N_D,W_60 in cGy/nC and r_cav in cm. N_D,W_60 is positive; r_cav is nonnegative and may be zero for parallel-plate chambers. Preserve historical factors/units without conversion and never infer a missing radius. Chamber-type-dependent formulas require separate source review before implementation. Each electrometer has up to two charge-range and up to two current-range factors, with user-entered range labels; at least one range is required. Factors must be finite positive numbers. Each calibration records its calibration date and due recalibration date.
- Instrument edits create immutable calibration versions; deletion retires the instrument from selection while preserving previous QA and audit history. Concurrent edits must not silently overwrite one another.
- Monthly and annual QA start with default site-local instruments and an explicit electrometer range. Each worksheet can save its own selection and QA date. Changing a selection/date after measurements are saved requires explicit confirmation to reset that worksheet’s measurements, results and completion; other worksheets remain unchanged. Store the factor, units, range, calibration date and due date with QA, preserving them through later inventory edits/deletions.
- Warnings compare the actual QA date, not the normalized reporting period or today's date, to the preserved due date: yellow from one calendar month before the due date through the due date; red after the due date. Past-due instruments remain usable, as confirmed by the user. Missing legacy due dates are labeled unknown and are never invented.
- Inventory and selection support are separate from formula translation. The existing baseline-comparison output formula remains unchanged; it does not separately multiply calibration coefficients. Other calculations must explicitly define factor usage during their own implementation.

## Workbook sources and mapping
Sources remain unchanged in the project root:
- `TrueBeam_SN5717_Monthly_After2026Annual.xlsx`: 19 worksheets, 906 formula cells.
- `Truebeam1_AnnualQA_2025_Final.xlsx`: 21 worksheets, 902 formula cells.

Generally map each substantive worksheet to a page, retaining familiar measurement groupings and cross-page calculation dependencies. Cover/checklist content can serve as session overview; lookup data belongs in configuration. Final mapping requires review.

Monthly scope starts with **E. Output (BaselineCompare)** and the **scanning energy method**. The exact scanning workflow/ranges need confirmation because the file contains `F. Energy (scanning and markus)` and other energy variants. Alternate Output/Energy sheets are reference material, not selectable methods for the first version. `L. VisionRT` is empty and supplies no implementable requirements.

Annual content includes equipment, procedures, PDD setup and measurements, symmetry/flatness, photon/electron TG-51, output factors, monthly baseline measurements, linearity/dose rate, wedge factors, gantry dependence, mechanical tests, MLC, EPID, CBCT dose, and kV planar tests. Automated image analysis is deferred; image-related pages initially record manually obtained results.

## Non-goals for the first version
DICOM listening/import/analysis and pylinac integration; longitudinal trends; machine comparisons; downloadable PDF generation; Active Directory integration; self-service password recovery; patient data; automatic promotion of annual results to machine baselines without an agreed workflow.

## Success criteria
1. Representative monthly and annual sessions reproduce agreed spreadsheet calculations and boundary behavior, with every mapped page accounted for.
2. An assigned primary editor can save, close, and resume without lost edits or cross-machine unauthorized access. Participants can be named without gaining editing access.
3. Configuration changes do not alter existing sessions or reports. Every active energy is included in monthly completion checks.
4. Locked records reject edits; administrator corrections retain the previous locked revision and a complete audit trail.
5. A readable report prints from the browser. Data survives restart and a tested backup/restore procedure.

## Decisions still needed
- Resolve workbook tolerance/formula discrepancies, exact scanning-method mapping, external references, and source error behavior.
- Define completion and locking rules for failed, incomplete, and not-applicable tests, including required comments.
- Primary editor reviews and locks their session; administrators unlock with a reason. Optional second sign-off identity/verification needs clarification before verified electronic signatures are implemented.
- Cross-site instrument reuse remains undecided.
- Decide whether annual monthly-baseline results can be explicitly promoted to a future machine baseline.
- Agree on local backup location/retention and eventual internal hosting constraints.

Design proposals live in [ARCHITECTURE.md](ARCHITECTURE.md); delivery criteria live in [PLAN.md](PLAN.md).
