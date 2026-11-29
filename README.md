# xMC_Extinction_Codes

Codes used to obtain the LMC, LMC2 and SMC extinction curve coefficients and reproduce the results in Sandhya & Khaire (2026).

---

## Installation

```bash
git clone https://github.com/sandhyasanil/xMC_Extinction_Codes.git
cd xMC_Extinction_Codes
pip install -r requirements.txt
```

---

## Repository layout

```
data/                   input data (see "Data provenance" below)
scripts/                scripts to reproduce the numbers, tables and figures given in the manuscript. 
scripts/figures/        generated plots
scripts/tables/         generated tables
scripts/numbers.json    json file consisting of all the numbers quoted in the paper. 
```

---

## The three curves

| class | default R(V) | calibrated R(V) range | calibration sample |
|---|---|---|---|
| `SMCExtinction` | 3.02 | 2.0–5.6 | 15 steep (bumpless) sightlines, Gordon et al. (2024) |
| `LMCExtinction` | 3.41 | 3.15–3.96 | 9 sightlines, Gordon et al. (2003) |
| `LMC2Extinction` | 2.76 | 1.68–3.41 | 8 supershell sightlines, Gordon et al. (2003) |

- **Wavelength range.** Calibrated for 3.3 < x ≤ 8 µm⁻¹ in the UV. Below x = 3.3 the curves are the CCM89
  Milky Way optical and NIR forms, unchanged. For the SMC, the calibrating data constrain A(λ)/A(V) only to the
  J band (5 sightlines keep J), and longer wavelengths are CCM. x > 8 µm⁻¹ is an extrapolation.
- **R(V) range.** Use only the calibrated ranges. The LMC range is narrow, so the LMC curve is close to a fixed template
  with a small R(V) adjustment.
- **Uncertainties.** Leave-one-out calibration uncertainty in fitted R(V): SMC 4.8 %, LMC 4.5 %,
  LMC2 4.2 %. Sightline scatter about the curves (16–84 % half-width of A/A(V)) at x = 4 and 8: SMC
  0.21 and 0.68, LMC 0.11 and 0.63, LMC2
  0.20 and 0.45.

---

## Reproducing the paper

```bash
python make_all.py                 # every table, figure and number (numbers.tex), plus REVISION_REPORT.md
python make_all.py --list          # the stages
```

`config.yaml` holds every setting (bounds, seeds, optimiser, data rules). The DE runs (`t3fit`) take a few hours
on 16 cores and are resumable. Results depend on the numpy/scipy versions (`revision/environment.txt`): other versions
give different seeds' coefficients with the same ΔR and curves.

---

## Data provenance

| file | origin |
|---|---|
| SMC sightlines | Gordon et al. (2024) foreground-corrected curves (Zenodo 11187458). Converted to A(λ)/A(V) with the photometric R(V); rows with NPTS = 0 removed (12.9 % of points); measurement-only uncertainties; points with fractional uncertainty above 30 % removed. MR12 Star 9 is not used (its R(V) = 2.92 ± 1.90 is unconstrained). |
| `data/smc_average_g24.csv` | SMC Average curve, Gordon et al. (2024) |
| LMC and LMC2 averages | Gordon et al. (2003) Table 4. Their published LMC and LMC2 uncertainty columns are identical, so the fits use uncertainties from the sightline scatter. The LMC K and LMC2 H points are not used in the full-curve χ². |
| `data/lmc_sightlines/*.csv`, `data/lmc2_sightlines/*.csv` | **digitised from the figures of Gordon et al. (2003)** (mean residual against the G03 FM90 fits -0.001 (LMC), +0.009 (LMC2); median RMS 0.11, 0.14). There are no uncertainties, so the fits are unweighted. Sk −69 206 is not used: its digitised curve failed the check against G03's FM90 fit. Sk −69 256 (LMC2) is excluded (R(V) = 0.64). |
| `data/*_published_rv.csv` | photometric R(V) from Gordon et al. (2003) and Gordon et al. (2024) |

---

## Limitations

- The coefficients are calibrated so that the fitted R(V) of the calibrating sightlines matches their photometric R(V).
  These comparisons are calibration residuals, not independent validation (see the leave-one-out numbers above and the
  paper).
- AzV 214 and SMC 5-398 are not described by the SMC curve.

## Citation

Please cite the paper and the software (see `CITATION.cff`).

## License

MIT (see `LICENSE`).
