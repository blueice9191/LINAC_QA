# Standalone DICOM feasibility - November 25, 2026

Scope: user-authorized local analysis only; no website integration, DB migration, workbook edits or clinical acceptance. Originals remain unchanged. The user confirmed Millennium120, CatPhan604, QC-3 (MV), QC kV-1 (kV), and FC-2.

## Measured outcome

20 jobs computed from all 21 RT images plus 88 CT slices; one accompanying RTSTRUCT inventoried but excluded. All 110 SHA-256 hashes unchanged. All numerical outputs finite; unavailable MTF values remain null. Independent DRGS/DRMLC normalization arithmetic matched; 20 diagnostic plots and rendered 25-page PDF reviewed.

| Test | Principal result |
|---|---|
| Static PF G0/G90/G180/G270 | Maximum combined pair errors 0.061/0.089/0.071/0.080 mm |
| Integrated rotational PF | Maximum 0.092 mm; mean absolute 0.025 mm; median 0.021 mm |
| DRGS / DRMLC | Maximum deviations 1.139% / 0.352%, configured threshold +/-2% |
| CatPhan604 | Thickness 1.928 mm; geometric mean 49.834 mm; MTF50 0.288 lp/mm |
| kV / MV IQ | Both kV images and MV computed; first kV MTF non-monotonic, unreliable estimate withheld |
| Field profiles | 6X, 10X, 6X FFF central profiles computed; EPID response, not water-tank dose |
| FC-2 | Six images; largest absolute field-to-BB center offset component 0.253 mm |

## Reproduction and retained local evidence

Python 3.13.7 and PyLinac 3.50.0 installed in `.runtime/pylinac-py313`; PyLinac metadata requires Python >=3.11. Website `.venv` unchanged. Run its `Scripts/python.exe` against these scripts, in order:

1. `scripts/dicom_pilot/inventory.py`
2. `scripts/dicom_pilot/analyze.py --mlc millennium`
3. `scripts/dicom_pilot/verify.py`
4. `scripts/dicom_pilot/report.py`

Outputs: `output/dicom_pilot/` contains inventory, results, exact dependency lock/environment, integrity checks, warnings and overlays. Review PDF: `output/pdf/DICOM_analysis_feasibility_2026-11-25.pdf`. Inputs, environments and generated outputs are local/ignored; Git stores code/docs only.

Classification is a reviewed sample-specific mapping using labels, acquisition metadata, pattern/phantom review and confirmed equipment. Inventory IDs follow sorted source paths; do not reuse this mapping for unrelated datasets. Future automation needs metadata/image classification with an uncertainty review queue. No DICOM data were uploaded.

## Interpretation limits and next decisions

- Legacy PF settings: 0.50 mm tolerance / 0.25 mm action; VMAT: 5 x 150 mm ROIs / +/-2%. Library-default imaging criteria are recorded in results, not adopted as site tolerances.
- Standard Millennium geometry used. Legacy custom HD arrangement has 58 pairs, unlike standard HD120's 60; no HD sample validated. `--mlc hd` is an explicit geometry option, not automatic identification.
- PF errors are residuals to fitted pickets; not independent bank errors or absolute planned positions. Single integrated RA image does not establish angle-resolved arc behavior.
- First kV MTF curve is non-monotonic; review orientation/alignment/sampling before accepting resolution. Other out-of-range MTF values are unavailable, not zero. Dependency deprecations and full-image VMAT ratio warnings retained; reported segment values finite and independently checked.
- FC-2 reports field/BB-center coincidence and radiation field widths. Full light-edge congruence needs acquisition registration/edge evidence beyond DICOM.
- Review reference results, site thresholds, result destinations, duplicate/re-analysis behavior and provenance before approving platform integration. PRD/ARCHITECTURE/PLAN continue to own application scope and design.

Primary sources: [PyLinac repository](https://github.com/jrkerns/pylinac), [3.50.0 package](https://pypi.org/project/pylinac/3.50.0/), and official [picket fence](https://pylinac.readthedocs.io/en/latest/picketfence.html), [VMAT](https://pylinac.readthedocs.io/en/latest/vmat_docs.html), [planar](https://pylinac.readthedocs.io/en/latest/planar_imaging.html), [CBCT](https://pylinac.readthedocs.io/en/latest/cbct.html) documentation. Latest docs show 3.51.0; execution used installed 3.50.0 APIs.
