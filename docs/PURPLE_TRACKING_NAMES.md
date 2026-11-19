# Purple monthly tracking names

November 18, 2026. The user selected fields through purple cell fill, superseding inferred tracking proposals. The revised workbook includes the additional energy.

## Delivered copy
`Purple_Monthly_Updated_Named.xlsx` is a separate copy containing 189 new workbook-scoped Excel names. The original `Purple_Monthly_Updated.xlsx` is unchanged. Names are identifiers, not clinical validation or formula repairs. The manifest [PURPLE_MONTHLY_SELECTION.json](PURPLE_MONTHLY_SELECTION.json) is the reviewable registry; it contains no source measurement/staff values.

| Worksheet | Purple positions | Logical named fields |
|---|---:|---:|
| Coversheet | 0 | 0 |
| Checklist | 0 | 0 |
| A. Safety Tests | 7 | 7 |
| B. Mechanical Tests | 51 | 50 |
| C. Photon Tests | 53 | 52 |
| D. Electron Tests | 35 | 34 |
| E. Output (BaselineCompare) | 21 | 20 |
| F. Energy (scanning and markus) | 39 | 20 |
| G. EDW | 7 | 6 |
| H. DMLC | 0 | 0 |
| I. ISOCal | 0 | 0 |
| J. Image QA | 0 | 0 |
| K. Daily QA Review | 0 | 0 |
| L. VisionRT | 0 | 0 |
| Key | 0 | 0 |
| E. Output (scanning chamber) | 0 | 0 |
| E. Output | 0 | 0 |
| F. Energy | 0 | 0 |
| F. Energy (Markus for e) | 0 | 0 |

213 purple positions reduce to 189 logical fields because merged-cell followers are not independent values. Only explicit solid RGB 7030A0 selections are bound. Unmarked cells are excluded from tracking; surrounding labels/formulas may still be read for interpretation. All unmarked tabs remain in the workbook.

## Preservation and tests
- Only xl/workbook.xml differs between source and delivered XLSX packages, with the new defined-name entries appended. Every other part is byte-identical, including cells, formulas, cached values, formatting, conditional formatting, images, controls, external links and print settings. Existing defined names remain intact.
- Desktop Excel 16 resolved every new name to its expected sheet and anchor cell. No external link updates were requested.
- On a disposable copy, one Safety status name followed C9 → C10 after row insertion → D10 after column insertion → F20 after cut/move. Save/reopen retained F20; deleting the target produced #REF!. The delivered copy was not subjected to those test edits.
- Names-only editing does not require changing formula caches; all source caches and errors are intentionally retained. This is not a new clinical recalculation check for the revised worksheet formulas.
- A general workbook exporter failed native-feature preservation and was rejected. The fallback changes only the definedNames block, then verifies package preservation and native Excel name resolution.

## Using names safely
- Extract by workbook-scoped name, never by the original coordinates in this registry. The coordinates are initial provenance only.
- Preserve the name-to-test identity when cloning masters for different linacs. Do not regenerate sequential identifiers after inserting rows or changing colors.
- New tracked items/energies require new unique identities appended to the registry. Existing names are not reassigned. The bootstrap scanner refuses already-named workbooks to prevent accidental renumbering.
- Cut/move was verified. Copy/paste duplication, overwriting a named cell or rebuilding tables can leave a name pointing to the old location or a semantically different value; names are not a guarantee against those changes. Validate labels, energy/method/unit semantics and expected names before accepting imports.
- Retirement is explicit metadata; preserve historical results. Removing a tracked cell may create #REF! and must be surfaced rather than silently replaced by another value.
- The platform does not yet implement this name-based importer or broken-name diagnostics; these are the acceptance requirements for that next task. The older coordinate-based Mapping review page has been retired; the name registry and catalog documents are authoritative for review.

## Selected blank
The purple-selected blank below is retained. Do not convert it to zero, PASS or an unselected field. Its intended test meaning/unit requires review.
- `QA_Monthly_0104` — C. Photon Tests!C53

## Field registry
| Excel name | Worksheet | Initial cell / merged range | Source type |
|---|---|---|---|
| QA_Monthly_0001 | A. Safety Tests | B3 | numeric or date |
| QA_Monthly_0002 | A. Safety Tests | B4 | text |
| QA_Monthly_0003 | A. Safety Tests | B5 | text |
| QA_Monthly_0004 | A. Safety Tests | C9 | recorded status |
| QA_Monthly_0005 | A. Safety Tests | C11 | recorded status |
| QA_Monthly_0006 | A. Safety Tests | C13 | recorded status |
| QA_Monthly_0007 | A. Safety Tests | C15 | recorded status |
| QA_Monthly_0008 | B. Mechanical Tests | B3 | numeric or date |
| QA_Monthly_0009 | B. Mechanical Tests | B4:C4 | text |
| QA_Monthly_0010 | B. Mechanical Tests | B11 | numeric or date |
| QA_Monthly_0011 | B. Mechanical Tests | C11 | numeric or date |
| QA_Monthly_0012 | B. Mechanical Tests | D11 | numeric or date |
| QA_Monthly_0013 | B. Mechanical Tests | E11 | numeric or date |
| QA_Monthly_0014 | B. Mechanical Tests | D18 | numeric or date |
| QA_Monthly_0015 | B. Mechanical Tests | E18 | numeric or date |
| QA_Monthly_0016 | B. Mechanical Tests | F18 | numeric or date |
| QA_Monthly_0017 | B. Mechanical Tests | D19 | recorded status (formula) |
| QA_Monthly_0018 | B. Mechanical Tests | E19 | recorded status (formula) |
| QA_Monthly_0019 | B. Mechanical Tests | F19 | recorded status (formula) |
| QA_Monthly_0020 | B. Mechanical Tests | D26 | numeric or date |
| QA_Monthly_0021 | B. Mechanical Tests | E26 | numeric or date |
| QA_Monthly_0022 | B. Mechanical Tests | F26 | numeric or date |
| QA_Monthly_0023 | B. Mechanical Tests | G26 | numeric or date |
| QA_Monthly_0024 | B. Mechanical Tests | D27 | recorded status (formula) |
| QA_Monthly_0025 | B. Mechanical Tests | E27 | recorded status (formula) |
| QA_Monthly_0026 | B. Mechanical Tests | F27 | recorded status (formula) |
| QA_Monthly_0027 | B. Mechanical Tests | G27 | recorded status (formula) |
| QA_Monthly_0028 | B. Mechanical Tests | D37 | numeric or date (formula) |
| QA_Monthly_0029 | B. Mechanical Tests | G37 | numeric or date (formula) |
| QA_Monthly_0030 | B. Mechanical Tests | D38 | numeric or date (formula) |
| QA_Monthly_0031 | B. Mechanical Tests | G38 | numeric or date (formula) |
| QA_Monthly_0032 | B. Mechanical Tests | C43 | numeric or date |
| QA_Monthly_0033 | B. Mechanical Tests | F43 | numeric or date |
| QA_Monthly_0034 | B. Mechanical Tests | C44 | numeric or date |
| QA_Monthly_0035 | B. Mechanical Tests | F44 | numeric or date |
| QA_Monthly_0036 | B. Mechanical Tests | C53 | numeric or date |
| QA_Monthly_0037 | B. Mechanical Tests | D53 | numeric or date |
| QA_Monthly_0038 | B. Mechanical Tests | E53 | numeric or date |
| QA_Monthly_0039 | B. Mechanical Tests | F53 | numeric or date |
| QA_Monthly_0040 | B. Mechanical Tests | C54 | recorded status (formula) |
| QA_Monthly_0041 | B. Mechanical Tests | D54 | recorded status (formula) |
| QA_Monthly_0042 | B. Mechanical Tests | E54 | recorded status (formula) |
| QA_Monthly_0043 | B. Mechanical Tests | F54 | recorded status (formula) |
| QA_Monthly_0044 | B. Mechanical Tests | C60 | numeric or date |
| QA_Monthly_0045 | B. Mechanical Tests | D60 | numeric or date |
| QA_Monthly_0046 | B. Mechanical Tests | E60 | numeric or date |
| QA_Monthly_0047 | B. Mechanical Tests | C61 | recorded status (formula) |
| QA_Monthly_0048 | B. Mechanical Tests | D61 | recorded status (formula) |
| QA_Monthly_0049 | B. Mechanical Tests | E61 | recorded status (formula) |
| QA_Monthly_0050 | B. Mechanical Tests | C67 | numeric or date |
| QA_Monthly_0051 | B. Mechanical Tests | D67 | recorded status (formula) |
| QA_Monthly_0052 | B. Mechanical Tests | C68 | numeric or date |
| QA_Monthly_0053 | B. Mechanical Tests | D68 | recorded status (formula) |
| QA_Monthly_0054 | B. Mechanical Tests | C69 | numeric or date |
| QA_Monthly_0055 | B. Mechanical Tests | D69 | recorded status (formula) |
| QA_Monthly_0056 | B. Mechanical Tests | C84 | recorded status |
| QA_Monthly_0057 | B. Mechanical Tests | C86 | recorded status |
| QA_Monthly_0058 | C. Photon Tests | B3 | numeric or date |
| QA_Monthly_0059 | C. Photon Tests | B4:C4 | text |
| QA_Monthly_0060 | C. Photon Tests | B13 | numeric or date |
| QA_Monthly_0061 | C. Photon Tests | C13 | numeric or date |
| QA_Monthly_0062 | C. Photon Tests | D13 | numeric or date |
| QA_Monthly_0063 | C. Photon Tests | E13 | numeric or date |
| QA_Monthly_0064 | C. Photon Tests | B14 | numeric or date |
| QA_Monthly_0065 | C. Photon Tests | C14 | numeric or date |
| QA_Monthly_0066 | C. Photon Tests | D14 | numeric or date |
| QA_Monthly_0067 | C. Photon Tests | E14 | numeric or date |
| QA_Monthly_0068 | C. Photon Tests | B15 | numeric or date |
| QA_Monthly_0069 | C. Photon Tests | C15 | numeric or date |
| QA_Monthly_0070 | C. Photon Tests | D15 | numeric or date |
| QA_Monthly_0071 | C. Photon Tests | E15 | numeric or date |
| QA_Monthly_0072 | C. Photon Tests | B16 | numeric or date |
| QA_Monthly_0073 | C. Photon Tests | C16 | numeric or date |
| QA_Monthly_0074 | C. Photon Tests | D16 | numeric or date |
| QA_Monthly_0075 | C. Photon Tests | E16 | numeric or date |
| QA_Monthly_0076 | C. Photon Tests | B17 | numeric or date |
| QA_Monthly_0077 | C. Photon Tests | C17 | numeric or date |
| QA_Monthly_0078 | C. Photon Tests | D17 | numeric or date |
| QA_Monthly_0079 | C. Photon Tests | E17 | numeric or date |
| QA_Monthly_0080 | C. Photon Tests | F29 | recorded status (formula) |
| QA_Monthly_0081 | C. Photon Tests | F30 | recorded status (formula) |
| QA_Monthly_0082 | C. Photon Tests | F31 | recorded status (formula) |
| QA_Monthly_0083 | C. Photon Tests | F32 | recorded status (formula) |
| QA_Monthly_0084 | C. Photon Tests | F33 | recorded status |
| QA_Monthly_0085 | C. Photon Tests | C40 | numeric or date |
| QA_Monthly_0086 | C. Photon Tests | D40 | numeric or date |
| QA_Monthly_0087 | C. Photon Tests | F40 | recorded status (formula) |
| QA_Monthly_0088 | C. Photon Tests | C41 | numeric or date |
| QA_Monthly_0089 | C. Photon Tests | D41 | numeric or date |
| QA_Monthly_0090 | C. Photon Tests | F41 | recorded status (formula) |
| QA_Monthly_0091 | C. Photon Tests | C42 | numeric or date |
| QA_Monthly_0092 | C. Photon Tests | D42 | numeric or date |
| QA_Monthly_0093 | C. Photon Tests | F42 | recorded status (formula) |
| QA_Monthly_0094 | C. Photon Tests | C43 | numeric or date |
| QA_Monthly_0095 | C. Photon Tests | D43 | numeric or date |
| QA_Monthly_0096 | C. Photon Tests | F43 | recorded status (formula) |
| QA_Monthly_0097 | C. Photon Tests | C44 | numeric or date |
| QA_Monthly_0098 | C. Photon Tests | D44 | numeric or date |
| QA_Monthly_0099 | C. Photon Tests | F44 | recorded status (formula) |
| QA_Monthly_0100 | C. Photon Tests | C51 | numeric or date |
| QA_Monthly_0101 | C. Photon Tests | F51 | recorded status (formula) |
| QA_Monthly_0102 | C. Photon Tests | C52 | numeric or date |
| QA_Monthly_0103 | C. Photon Tests | F52 | recorded status (formula) |
| QA_Monthly_0104 | C. Photon Tests | C53 | blank |
| QA_Monthly_0105 | C. Photon Tests | F53 | recorded status |
| QA_Monthly_0106 | C. Photon Tests | C56 | numeric or date |
| QA_Monthly_0107 | C. Photon Tests | F56 | recorded status (formula) |
| QA_Monthly_0108 | C. Photon Tests | C57 | numeric or date |
| QA_Monthly_0109 | C. Photon Tests | F57 | recorded status (formula) |
| QA_Monthly_0110 | D. Electron Tests | B3 | numeric or date |
| QA_Monthly_0111 | D. Electron Tests | B4:C4 | text |
| QA_Monthly_0112 | D. Electron Tests | C13 | numeric or date |
| QA_Monthly_0113 | D. Electron Tests | D13 | numeric or date |
| QA_Monthly_0114 | D. Electron Tests | E13 | numeric or date |
| QA_Monthly_0115 | D. Electron Tests | F13 | numeric or date |
| QA_Monthly_0116 | D. Electron Tests | C14 | numeric or date |
| QA_Monthly_0117 | D. Electron Tests | D14 | numeric or date |
| QA_Monthly_0118 | D. Electron Tests | E14 | numeric or date |
| QA_Monthly_0119 | D. Electron Tests | F14 | numeric or date |
| QA_Monthly_0120 | D. Electron Tests | C15 | numeric or date |
| QA_Monthly_0121 | D. Electron Tests | D15 | numeric or date |
| QA_Monthly_0122 | D. Electron Tests | E15 | numeric or date |
| QA_Monthly_0123 | D. Electron Tests | F15 | numeric or date |
| QA_Monthly_0124 | D. Electron Tests | C16 | numeric or date |
| QA_Monthly_0125 | D. Electron Tests | D16 | numeric or date |
| QA_Monthly_0126 | D. Electron Tests | E16 | numeric or date |
| QA_Monthly_0127 | D. Electron Tests | F16 | numeric or date |
| QA_Monthly_0128 | D. Electron Tests | F31 | recorded status (formula) |
| QA_Monthly_0129 | D. Electron Tests | F32 | recorded status (formula) |
| QA_Monthly_0130 | D. Electron Tests | F33 | recorded status (formula) |
| QA_Monthly_0131 | D. Electron Tests | F34 | recorded status (formula) |
| QA_Monthly_0132 | D. Electron Tests | C44 | numeric or date |
| QA_Monthly_0133 | D. Electron Tests | D44 | numeric or date |
| QA_Monthly_0134 | D. Electron Tests | F44 | recorded status (formula) |
| QA_Monthly_0135 | D. Electron Tests | C45 | numeric or date |
| QA_Monthly_0136 | D. Electron Tests | D45 | numeric or date |
| QA_Monthly_0137 | D. Electron Tests | F45 | recorded status (formula) |
| QA_Monthly_0138 | D. Electron Tests | C46 | numeric or date |
| QA_Monthly_0139 | D. Electron Tests | D46 | numeric or date |
| QA_Monthly_0140 | D. Electron Tests | F46 | recorded status (formula) |
| QA_Monthly_0141 | D. Electron Tests | C47 | numeric or date |
| QA_Monthly_0142 | D. Electron Tests | D47 | numeric or date |
| QA_Monthly_0143 | D. Electron Tests | F47 | recorded status (formula) |
| QA_Monthly_0144 | E. Output (BaselineCompare) | B3 | numeric or date |
| QA_Monthly_0145 | E. Output (BaselineCompare) | B4:C4 | text |
| QA_Monthly_0146 | E. Output (BaselineCompare) | G34 | numeric or date (formula) |
| QA_Monthly_0147 | E. Output (BaselineCompare) | H34 | recorded status (formula) |
| QA_Monthly_0148 | E. Output (BaselineCompare) | G35 | numeric or date (formula) |
| QA_Monthly_0149 | E. Output (BaselineCompare) | H35 | recorded status (formula) |
| QA_Monthly_0150 | E. Output (BaselineCompare) | G36 | numeric or date (formula) |
| QA_Monthly_0151 | E. Output (BaselineCompare) | H36 | recorded status (formula) |
| QA_Monthly_0152 | E. Output (BaselineCompare) | G37 | numeric or date (formula) |
| QA_Monthly_0153 | E. Output (BaselineCompare) | H37 | recorded status (formula) |
| QA_Monthly_0154 | E. Output (BaselineCompare) | G38 | numeric or date (formula) |
| QA_Monthly_0155 | E. Output (BaselineCompare) | H38 | recorded status (formula) |
| QA_Monthly_0156 | E. Output (BaselineCompare) | G41 | numeric or date (formula) |
| QA_Monthly_0157 | E. Output (BaselineCompare) | H41 | recorded status (formula) |
| QA_Monthly_0158 | E. Output (BaselineCompare) | G42 | numeric or date (formula) |
| QA_Monthly_0159 | E. Output (BaselineCompare) | H42 | recorded status (formula) |
| QA_Monthly_0160 | E. Output (BaselineCompare) | G43 | numeric or date (formula) |
| QA_Monthly_0161 | E. Output (BaselineCompare) | H43 | recorded status (formula) |
| QA_Monthly_0162 | E. Output (BaselineCompare) | G44 | numeric or date (formula) |
| QA_Monthly_0163 | E. Output (BaselineCompare) | H44 | recorded status (formula) |
| QA_Monthly_0164 | F. Energy (scanning and markus) | B3 | numeric or date |
| QA_Monthly_0165 | F. Energy (scanning and markus) | B4:C4 | text |
| QA_Monthly_0166 | F. Energy (scanning and markus) | G18:G19 | numeric or date (formula) |
| QA_Monthly_0167 | F. Energy (scanning and markus) | H18:H19 | recorded status (formula) |
| QA_Monthly_0168 | F. Energy (scanning and markus) | G20:G21 | numeric or date (formula) |
| QA_Monthly_0169 | F. Energy (scanning and markus) | H20:H21 | recorded status (formula) |
| QA_Monthly_0170 | F. Energy (scanning and markus) | G22:G23 | numeric or date (formula) |
| QA_Monthly_0171 | F. Energy (scanning and markus) | H22:H23 | recorded status (formula) |
| QA_Monthly_0172 | F. Energy (scanning and markus) | G24:G25 | numeric or date (formula) |
| QA_Monthly_0173 | F. Energy (scanning and markus) | H24:H25 | recorded status (formula) |
| QA_Monthly_0174 | F. Energy (scanning and markus) | G26:G27 | numeric or date (formula) |
| QA_Monthly_0175 | F. Energy (scanning and markus) | H26:H27 | recorded status (formula) |
| QA_Monthly_0176 | F. Energy (scanning and markus) | G30:G31 | numeric or date (formula) |
| QA_Monthly_0177 | F. Energy (scanning and markus) | H30:H31 | recorded status (formula) |
| QA_Monthly_0178 | F. Energy (scanning and markus) | G32:G33 | numeric or date (formula) |
| QA_Monthly_0179 | F. Energy (scanning and markus) | H32:H33 | recorded status (formula) |
| QA_Monthly_0180 | F. Energy (scanning and markus) | G34:G35 | numeric or date (formula) |
| QA_Monthly_0181 | F. Energy (scanning and markus) | H34:H35 | recorded status (formula) |
| QA_Monthly_0182 | F. Energy (scanning and markus) | G36:G37 | numeric or date (formula) |
| QA_Monthly_0183 | F. Energy (scanning and markus) | H36:H37 | recorded status (formula) |
| QA_Monthly_0184 | G. EDW | B3 | numeric or date |
| QA_Monthly_0185 | G. EDW | B4:C4 | text |
| QA_Monthly_0186 | G. EDW | I22 | numeric or date (formula) |
| QA_Monthly_0187 | G. EDW | J22 | recorded status |
| QA_Monthly_0188 | G. EDW | I23 | numeric or date (formula) |
| QA_Monthly_0189 | G. EDW | J23 | recorded status |
