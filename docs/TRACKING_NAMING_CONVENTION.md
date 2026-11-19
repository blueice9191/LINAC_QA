# Tracking naming and future additions

November 19, 2026. User-requested design and naming v2. The workbook has been named and verified; automatic platform discovery/import is not yet implemented.

## Convention
`QA_Monthly_<section>_<sequence>`, workbook scope. Use at least four digits, for example `QA_Monthly_B6_0001`. Excel names are case-insensitive. Use one tracking name per logical value/merged anchor; avoid aliases or copying one identifier onto a different measurement.

B4.1 uses `B4_1`; B4.2 uses `B4_2`. The source’s two F groups use `F_Photon` and `F_Electron`. Worksheet metadata uses `B_META`, etc. These namespaces are recorded explicitly in the catalog, not guessed from display headings.

## Add a new field to an existing section
1. Place the new measurement in the workbook. Purple is the authoring selection aid; ongoing import resolves names rather than scanning fill colors.
2. Choose the next never-used suffix in that section, including retired/reserved suffixes. B6 currently has six names, so its next is `QA_Monthly_B6_0007`. Do not renumber the six existing fields.
3. Use Excel Formulas → Define Name, workbook scope, and point the name to the exact value cell (or merged anchor).
4. Register that name’s label, metric/role, unit, energy/axis/setup dimensions and section in the catalog. A name alone cannot distinguish a percentage from an angle or a result from a recorded status.
5. Inherit the section’s configured date/physicist links or explicitly provide new named metadata. Validate name resolution, values, blank/error behavior and compatibility before publishing trends.

Future importer behavior: recognize pattern-matching names as candidates, associate known namespaces, and report new/unconfigured fields for metadata confirmation. Unknown sections, duplicate/conflicting references, missing names or #REF! must be flagged. Detection is not automatic approval to chart a number.

## Date and physicist links
Each worksheet has one selected date and physicist pair, stored once in its META namespace. Every group explicitly references the pair through `report_context.measurement_date.excel_name` and `report_context.performed_by.excel_name`. Mechanical B1/B2/B3/B4.1/B4.2/B5/B6/B7/B9 all reference B_META_0001 and B_META_0002. Reports must use those linked values, not today’s date, reporting period or another group’s performer.

If B6 is performed on a different day/by a different person, add separate selected metadata cells with an unused namespace such as B6_META and configure B6’s override. An importer must not invent separate dates/people from one shared cell. Workbook name text is attribution, not independently authenticated sign-off.

## Structural edits and retirement
Excel normally adjusts names on row/column insertions and cut/move; these were tested. Copy/paste, overwriting a cell or rebuilding a table may preserve a technically valid reference with the wrong meaning, so semantic checks remain necessary. Never reuse a retired name for another metric. Preserve historical series and explicit retirement metadata; broken references are not zero/PASS.

## Explicit v1 migration
The user authorized replacing global numeric names with section-based names in Update2. TRACKING_NAME_MIGRATION_V2.json records continuing identities and retired/replacement metrics. Previous workbook versions remain unchanged. This is an exceptional migration, not permission to regenerate identities on every scan.
