# Monthly workbook pilot assessment

November 18, 2026. Read-only package inspection plus native desktop Excel recalculation on an isolated read-only copy. The user approved the revised PRD, architecture and plan, Excel verification and extraction design. Monthly output is explicitly confirmed as a normalized ratio.

## Source integrity
- Source: `TrueBeam_SN5717_Monthly_After2026Annual.xlsx`.
- SHA-256 before/after: `264f4b25c5c45caaa5b1708a9af5edaee2ea6b0992b7fe5e3ef5d5feebb5667a`.
- Disposable review copy remained byte-identical too. Excel opened it read-only, with macro execution/events and external-link updates disabled, recalculated in memory, then closed without saving. No source formulas, values or external references were repaired.
- Excel version 16.0 was exercised successfully. This checks the selected output path, not all Excel features or clinical validity.

## Structural findings
- 19 worksheets and 906 formula cells; no missing formula-cache values found in the supplied file. Existing caches do not prove freshness in future uploads.
- Four external-link parts and external defined names for instrument/machine/staff lists; three energy-method formula cells contain external references. Validate dropdown/link behavior separately before creating new-session templates.
- No embedded VBA project, Excel tables, charts or connections part found. Three drawing XML parts are present. No worksheet-protection element found; protection alone would not establish record immutability.
- 124 saved Excel error cells: 8 in baseline-comparison output, 40 in scanning/Markus energy, 8 in alternate scanning output, and 34 in each of two alternate energy sheets. Do not assume all errors are decommissioned energies.
- Baseline-comparison output F9/F11 uses a two-year calibration interval with a 60-day warning. This differs from the former web policy of one calendar month before a stored due date. No policy harmonization has been applied.

| Worksheet | Formula cells | Saved error cells |
|---|---:|---:|
| Coversheet | 0 | 0 |
| Checklist | 0 | 0 |
| A. Safety Tests | 0 | 0 |
| B. Mechanical Tests | 25 | 0 |
| C. Photon Tests | 40 | 0 |
| D. Electron Tests | 42 | 0 |
| E. Output (BaselineCompare) | 53 | 8 |
| F. Energy (scanning and markus) | 108 | 40 |
| G. EDW | 12 | 0 |
| H. DMLC | 7 | 0 |
| I. ISOCal | 0 | 0 |
| J. Image QA | 0 | 0 |
| K. Daily QA Review | 0 | 0 |
| L. VisionRT | 0 | 0 |
| Key | 0 | 0 |
| E. Output (scanning chamber) | 41 | 8 |
| E. Output | 38 | 0 |
| F. Energy | 263 | 34 |
| F. Energy (Markus for e) | 277 | 34 |

## Native Excel result check
- The eight populated output values G33:G36 and G39:G42 and corresponding H-column statuses matched native Excel full recalculation exactly at captured double precision. Independent arithmetic using the recorded inputs agreed within 3e-16 in the output ratio. This is numerical agreement, not a clinical tolerance.
- G43:H44 retained #DIV/0!; I43/I44 explicitly say Decommissioned. Retain the raw errors and source disposition; do not publish these as zero, PASS, or new measurements.
- No external sources were refreshed. This result does not establish that the external energy workflows work offline. No recalculated workbook was saved, so the write/reopen/extract round trip remains to be tested on a later pilot QA copy.

## Agreed initial extraction contract
Mapping ID: `monthly-output-baselinecompare-v1` (design only). Metric: `monthly.output.normalized_ratio`; unit: `ratio`, reference normalization: 1, as confirmed by the user. Preserve full numeric precision and workbook-recorded status. Never infer a missing status or translate a source error into a result.

| Stable energy ID | Source energy cell | Readings | Mean / corrected | Result / status | Baseline row |
|---|---|---|---|---|---|
| photon.6x | A33 | B33:D33 | E33:F33 | G33:H33 | A20:E20 |
| photon.6xfff | A34 | B34:D34 | E34:F34 | G34:H34 | A21:E21 |
| photon.10x | A35 | B35:D35 | E35:F35 | G35:H35 | A22:E22 |
| photon.10xfff | A36 | B36:D36 | E36:F36 | G36:H36 | A23:E23 |
| electron.6mev | A39 | B39:D39 | E39:F39 | G39:H39 | A24:E24 |
| electron.9mev | A40 | B40:D40 | E40:F40 | G40:H40 | A25:E25 |
| electron.12mev | A41 | B41:D41 | E41:F41 | G41:H41 | A26:E26 |
| electron.15mev | A42 | B42:D42 | E42:F42 | G42:H42 | A27:E27 |

All mapped cells are on `E. Output (BaselineCompare)`. I43/I44 disposition labels and A43:H44 errors are also captured for omitted/decommissioned-row diagnostics. The eight populated rows are source examples, not a permanent energy whitelist: validate machine energy configuration on each master before use.

Required record metadata: source machine B5; measurement date B3/D14; separately selected reporting period, site/linac ID and responsible account; master/template version; file revision/hash; extraction mapping version; import actor/time and diagnostics. Match workbook machine/date to the platform record before accepting it. Retain original energy label alongside stable ID; validate headers, formulas/structure and baseline references so row insertions cannot silently shift mappings.

Per-result provenance includes the three raw readings (blank distinct from zero), baseline raw/corrected reading and TG-51 factor, current and baseline temperature/pressure, depth/setup, extracted ratio and original status. Manual labels and source formulas are reference material, not instructions to execute.

## Export-table proposal
First inspect/extract directly through the agreed versioned mapping without modifying Excel. For subsequent flexible masters, propose a Results export table in an approved disposable/master copy with columns TestID, EnergyID, Value, Unit, RecordedStatus, BaselineVersion and MeasurementDate. Metadata holds MachineID, mapping version and master ID. Source formulas feed values; no duplicate calculation engine. Confirm formula/unit semantics, mapping maintenance and publication checks for each template version. No export table has been inserted.

## Remaining pilot work
1. Prepare separately labeled master and two QA copies; distinguish historical source entries from new trial input. Agree what is cleared; never infer input cells only from color/protection.
2. Test desktop Excel edits, deliberate recalculation, save, close and reimport; reject wrong machine/period, missing caches, source errors and changed mappings. A file hash identifies bytes but does not prove recalculation.
3. Show two synthetic trial periods as normalized-ratio trends with full revision provenance. Do not confuse imported source examples with performed QA.
4. Verify master edits leave previous QA bytes/results unchanged. Review pilot findings before retiring Instruments/web-entry pages.
5. Verify SharePoint connectivity, permissions/version identity and locking separately; no Microsoft 365 connection is configured by this assessment.

Related source discrepancy register: [WORKBOOK_REVIEW.md](WORKBOOK_REVIEW.md). Its worksheet-to-web page mapping is historical and suspended.
