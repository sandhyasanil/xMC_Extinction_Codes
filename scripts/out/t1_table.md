| id | line | location | quantity | draft | reproduced (draft Table 1) | v21 SMC | status | explanation |
|---|---|---|---|---|---|---|---|---|
| N006 | 115 | Abstract | SMC median red. chi2 at photometric R(V) (abstract) | 0.9 | 0.9451 |  | CONFLICT | No 16-sightline computation gives this. It equals the 13-sightline median (AzV 214, SMC 5-398, Star 9 excluded) rounded to 1 dp; Sec 5.2 quotes the 16-sightline value for the same claim. |
| N010 | 115 | Abstract | LMC2 Delta_R UV | 10.3% | 10.28 |  | OK |  |
| N004 | 115 | Abstract | LMC sample size 9 | 9 | see T2 |  | CONFLICT | G03 LMC average has 10; Sk -69 206 omitted without explanation (its digitised curve is offset from G03's FM90 fit, T2.4/T2.8). Decision C7. |
| N001 | 115 | Abstract | Validity limit x <= 8 (1250 A) | 1250 A |  |  | CONFLICT | Text says 8; README and model X_RANGE say 8.7; SMC data stop at 8.08-8.17. Decide in B3/T3.6. |
| N002 | 115 | Abstract | Long-wavelength validity end 2.2 micron (K) | 2.2 micron | 0 |  | CONFLICT | No SMC calibrating sightline keeps H or K after the 30 % cut and only 5 keep J; beyond J the SMC curve is CCM, not calibrated (B2/B6). |
| N007 | 115 | Abstract | SMC median red. chi2, CCM89 MW at photometric R(V) (16) | 4.1 | 4.062 |  | OK | Independent of the SMC coefficients. |
| N005 | 115 | Abstract | Sample sizes SMC 16, LMC2 8 | 8 |  |  | DEFINITION | Match the repo data (SMC 16, LMC2 8 after excluding Sk -69 256). |
| N003 | 115 | Abstract | Sample sizes SMC 16, LMC2 8 | 16 |  |  | DEFINITION | Match the repo data (SMC 16, LMC2 8 after excluding Sk -69 256). |
| N009 | 115 | Abstract | LMC Delta_R UV | 6.0% | 5.989 |  | OK |  |
| N008 | 115 | Abstract | SMC Delta_R UV, in-sample (abstract, Sec 4) | 3.8% | 3.793 |  | OK |  |
| N017 | 536 | Sec 2 | Quality cut | 30% | 0.2876 |  | OK | Data are consistent with a 30 % cut (largest kept 0.288, smallest dropped 0.376), not the README's 15 %. The cut is on the error that includes sigma_R(V) (T2.10). |
| N020 | 537 | Sec 2 | 10 A binning | 10 A | 1.776e-15 |  | OK | Repo Star 9 file = Sandhya's 10 A plain-mean binning of the unbinned curve, to machine precision. AzV 456 file is binned the same way (not re-derived here). |
| N018 | 537 | Sec 2 | Star 9 points removed by a 30 % cut | 90% | 90.08 |  | OK | Fraction of G24 rows below the UV truncation with fractional |A/A(V)| error > 0.30 (repo error definition). |
| N019 | 537 | Sec 2 | Star 9 '100 %' cut | 100% | 14 |  | OK | Reproduced: the unbinned Star 9 file drops exactly the rows with fractional error > 1 below the UV truncation. |
| N021 | 538 | Sec 2 | Star 9 low-extinction points fractional error < 5 % | <5% |  |  | UNVERIFIED | Quantity unclear (which points); not reproduced. |
| N022 | 540 | Sec 2 | Lyman-alpha removal | x ~ 8.22 micron^-1 | 8.076 |  | CONFLICT | No window: the SMC data are truncated at x = 8.08-8.17 (per sightline) and everything above is dropped, including valid points at 8.4-8.76. The text and README describe a dip removal and x <= 8.7. |
| N023 | 556 | Sec 2 | LMC digitised minus G03 FM90, mean (x > 3) | -0.001 | -0.001455 |  | OK | A/A(V) units, mean of per-sightline means. RMS (not in draft) in T2.8. |
| N024 | 556 | Sec 2 | LMC2 digitised minus G03 FM90, mean | 0.008 | 0.009371 |  | CONFLICT | Reproduced value differs by one unit in the last digit; definition (pooled vs mean of means) not stated. |
| N025 | 560 | Sec 2 | Digitised points per LMC/LMC2 sightline | ~100 | see T2 |  | OK | ~100 UV, 6 optical-NIR (Sk -69 108: 5). |
| N026 | 560 | Sec 2 | Digitised points per LMC/LMC2 sightline | 6 | see T2 |  | OK | ~100 UV, 6 optical-NIR (Sk -69 108: 5). |
| N032 | 566 | Sec 2 | LMC2 A(H)/A(V) recomputed | 0.150 +- 0.045 | 0.1512 |  | OK | Mean reproduced from the digitised curves; the draft's error (0.045) is larger than the standard error here (T2.6). |
| N031 | 566 | Sec 2 | LMC A(K)/A(V) recomputed from sightlines | 0.094 +- 0.027 | 0.08045 |  | UNVERIFIED | From the 9 digitised curves (Sk -69 206 has no K point) the mean differs; the draft cites G03 Tables 1-2 (photometry) - method not in the repo. Ask Sandhya. |
| N033 | 567 | Sec 2 | Fraction of LMC average chi2 from K | 99% | 98.76 |  | OK |  |
| N034 | 567 | Sec 2 | Fraction of LMC2 average chi2 from H | 49% | 49.26 |  | OK |  |
| N035 | 568 | Sec 2 | LMC sample size 9 | 9 | see T2 |  | CONFLICT | G03 LMC average has 10; Sk -69 206 omitted without explanation (its digitised curve is offset from G03's FM90 fit, T2.4/T2.8). Decision C7. |
| N036 | 568 | Sec 2 | LMC2 sample before exclusion | 9 |  |  | DEFINITION | G03 lists 9 (incl. Sk -69 256); wording should say 9 in G03, 8 used. |
| N038 | 571 | Sec 2 | Sample sizes SMC 16, LMC2 8 | 8 |  |  | DEFINITION | Match the repo data (SMC 16, LMC2 8 after excluding Sk -69 256). |
| N041 | 688 | Sec 3 | ... to LMC average incl. K | 145 | 144.9 |  | OK |  |
| N040 | 688 | Sec 3 | ... to LMC2 average | 4.3 | 4.308 |  | OK |  |
| N039 | 688 | Sec 3 | CCM89 optical-NIR red. chi2 to SMC average | 0.85 | 0.8584 |  | CONFLICT | Rounding: x < 3.3, nominal R(V), dof = N; the value rounds up, the draft prints it rounded down. |
| N043 | 689 | Sec 3 | ... to dust_extinction LMC average | 91 | 7.355 |  | UNVERIFIED | With dust_extinction's K value and the G03 errors the value is far lower; the draft's number is not reproduced. Ask Sandhya how it was computed. |
| N044 | 690 | Sec 3 | ... to LMC average without K | 1.6 | 1.583 |  | OK |  |
| N045 | 728 | Sec 3 | Fit range 8 <= x <= 9 (Sec 3) | 8 <= x <= 9 micron^-1 | 8.174 |  | CONFLICT | No data above x = 8.17 are used for the SMC; the LMC/LMC2 digitised data reach 8.62-8.65 and are used to the end. T3.6/B3. |
| N046 | 728 | Sec 3 | Validity limit x <= 8 (1250 A) | x <= 8 micron^-1 |  |  | CONFLICT | Text says 8; README and model X_RANGE say 8.7; SMC data stop at 8.08-8.17. Decide in B3/T3.6. |
| N047 | 752 | Sec 4 | CCM a(3.3), b(3.3) | 0.66208 | 0.6621 |  | OK | Evaluated from the CCM polynomials in _common.py. |
| N048 | 752 | Sec 4 | CCM a(3.3), b(3.3) | 3.53402 | 0.6621 |  | OK | Evaluated from the CCM polynomials in _common.py. |
| N049 | 756 | Sec 4 | Continuity tolerance after rounding | 1e-4 | -9.651e-05 |  | OK | Largest |residual| over the families is below 1e-4 (LMC a: 9.7e-5). |
| N052 | 764 | Sec 4 | Parameter counts | 3 |  |  | DEFINITION | Match the model (SMC 9, LMC/LMC2 7). |
| N054 | 765 | Sec 4 | G03 bump centres within about 5 % of 4.6 | about 5% |  |  | EXTERNAL | G03 x0 range 4.36-4.72 (TASK-03 D6.1, Vikram checked); largest offset is 5.2 %. |
| N057 | 766 | Sec 4 | SMC bump fraction of A/A(V) | about 5% | 2.687 | 4.523 | STALE-v21 | Rounded to integer percent. |
| N055 | 766 | Sec 4 | SMC a3, b3 'about 0.007' | about 0.007 | 0.06051 | 0.007156 | STALE-v21 | True for v21 (a3 = 0.0071, b3 = 0.0072). Draft Table 1: a3 < 0, b3 = 0.061. |
| N056 | 766 | Sec 4 | SMC bump term at x = 4.6, R(V) = 3.02 | 0.13 | 0.0775 | 0.1327 | STALE-v21 | (a3 + b3/R)/gamma. |
| N059 | 777 | Sec 4 | Parameter counts | 7 |  |  | DEFINITION | Match the model (SMC 9, LMC/LMC2 7). |
| N058 | 777 | Sec 4 | Parameter counts | 9 |  |  | DEFINITION | Match the model (SMC 9, LMC/LMC2 7). |
| N060 | 780 | Sec 4 | R(V) bounds 1-8 | 1 to 8 |  |  | DEFINITION | Sightline fits use [1, 8]; note the average-curve fits in make_tables.py use [1, 6]. |
| N061 | 791 | Sec 4 | LMC sample size 9 | 9 and 8 | see T2 |  | CONFLICT | G03 LMC average has 10; Sk -69 206 omitted without explanation (its digitised curve is offset from G03's FM90 fit, T2.4/T2.8). Decision C7. |
| N063 | 792 | Sec 4 | LMC R(V) span vs typical uncertainty 'two to three times' | two to three times |  |  | CONFLICT | Span 0.81 is 3.9 x the median sigma_R (0.21) and 2.3 x the largest (0.36); 'two to three' holds only against the largest. |
| N062 | 792 | Sec 4 | Calibrated R(V) ranges | 3.15--3.96 |  |  | DEFINITION | Min-max of the photometric R(V) of each sample (SMC 2.00-5.61). Sec 6.3.2 has 'upper and lower' reversed (B8.3). |
| N064 | 794 | Sec 4 | 1/R(V) of Sk -69 265 | ~0.6 | 1.68 |  | DEFINITION | 1/1.68; trivially correct. |
| N065 | 797 | Sec 4 | CCM two-step regression method numbers | ~3 |  |  | UNVERIFIED | No code for the CCM-method fit in the repo or task-01-03 record (TASK-03 E10 'ASK SANDHYA'). T6.3 will recompute. |
| N067 | 800 | Sec 4 | CCM two-step regression method numbers | 0.8 |  |  | UNVERIFIED | No code for the CCM-method fit in the repo or task-01-03 record (TASK-03 E10 'ASK SANDHYA'). T6.3 will recompute. |
| N066 | 800 | Sec 4 | CCM two-step regression method numbers | x >~ 7 micron^-1 |  |  | UNVERIFIED | No code for the CCM-method fit in the repo or task-01-03 record (TASK-03 E10 'ASK SANDHYA'). T6.3 will recompute. |
| N068 | 801 | Sec 4 | CCM two-step regression method numbers | 37 |  |  | UNVERIFIED | No code for the CCM-method fit in the repo or task-01-03 record (TASK-03 E10 'ASK SANDHYA'). T6.3 will recompute. |
| N069 | 870 | Sec 4 | Nominal R(V) of the averages | 3.02; 3.41; 2.76 |  |  | EXTERNAL | G24 / G03. |
| N070 | 881 | Sec 4 | DE seeds (5) and chi2 tolerance (5 %) | 5 |  |  | DEFINITION | Task-01 settings (config/autocal.yaml there); task-04 keeps them (config.yaml). |
| N071 | 885 | Sec 4 | DE seeds (5) and chi2 tolerance (5 %) | within 5% of minimum |  |  | DEFINITION | Task-01 settings (config/autocal.yaml there); task-04 keeps them (config.yaml). |
| N075 | 887 | Sec 4 | SMC Delta_R UV, manual coefficients (Sec 4) | 4.6% | 4.642 |  | OK | Labelled manual in the text; correct for v21. |
| N073 | 887 | Sec 4 | SMC chi2 to average, manual (Sec 4) | 3.1 | 3.136 |  | MISLABEL | Same definition as N072, v21 coefficients. |
| N072 | 887 | Sec 4 | SMC chi2 to average, automated (Sec 4: 'UV average') | 2.4 | 2.436 |  | MISLABEL | Equals Table 2's 'all points, dominant point removed' column, not a UV-only chi2. App A uses a third definition (task-01: UV, x <= 8). |
| N074 | 887 | Sec 4 | SMC Delta_R UV, in-sample (abstract, Sec 4) | 3.8% | 3.793 |  | OK |  |
| N077 | 889 | Sec 4 | LMC Delta_R automated | 5% | 5.02 |  | OK | Task-01. |
| N076 | 889 | Sec 4 | LMC Delta_R UV | 6% | 5.989 |  | OK |  |
| N078 | 890 | Sec 4 | LMC2 chi2, automated | 0.07 | 0.07462 |  | OK | Task-01 step-2 chi2 of the adopted (lowest Delta_R) seed; task-01 definition. |
| N080 | 890 | Sec 4 | LMC2 Delta_R automated | 10.1% | 10.07 |  | OK |  |
| N079 | 890 | Sec 4 | LMC2 chi2, manual | 0.09 | 0.09048 |  | OK | Task-01 definition; Table 2's chi2_UV (different dof/range) is the other value. |
| N081 | 890 | Sec 4 | LMC2 Delta_R UV | 10.3% | 10.28 |  | OK |  |
| N083 | 895 | Sec 4 | LMC2 chi2, trade-off | 0.143 | 0.143 |  | OK |  |
| N082 | 895 | Sec 4 | LMC2 Delta_R, trade-off | 8.2% | 8.18 |  | MISLABEL | This is the nested leave-one-out (out-of-sample) value; Sec 4 calls it in-sample. |
| N084 | 902 | Sec 4 | SMC Delta_R LOO, automated | 4.6% | 4.638 |  | OK | Task-01 LOO; coincides with the v21 in-sample value at 1 dp. |
| N085 | 902 | Sec 4 | LMC Delta_R LOO, automated | 5.3% | 5.345 |  | OK |  |
| N087 | 902 | Sec 4 | LMC Delta_R LOO, trade-off | 5.5% | 5.52 |  | OK |  |
| N086 | 902 | Sec 4 | SMC Delta_R LOO, trade-off range | 4.5--4.9% | 4.541 |  | OK | Min; max is ledger M11. |
| N088 | 903 | Sec 4 | LMC2 Delta_R LOO, automated | 10.1% | 10.06 |  | OK |  |
| N089 | 903 | Sec 4 | LMC2 Delta_R LOO, trade-off (Sec 4) | 8.1% | 8.18 |  | CONFLICT | Same quantity as N082/N543 but printed one unit lower in the last digit. |
| N090 | 995 | Sec 5.1 | SMC, LMC2 best-fit R(V) of average vs nominal (%) | within 0.4% | 0.2722 |  | OK | SMC +0.27 %, LMC2 -0.24 %. |
| N091 | 996 | Sec 5.1 | LMC best-fit R(V) of average vs nominal (%) | about 4% | -3.533 |  | OK |  |
| N092 | 997 | Sec 5.1 | LMC best-fit R(V) without K | 3.41 +- 0.03 | 3.413 |  | OK |  |
| N093 | 1001 | Sec 5.1 | LMC chi2 to average, all points | 33.6 | 33.55 |  | OK |  |
| N095 | 1003 | Sec 5.1 | LMC chi2 to average without K | 0.43 | 0.4336 |  | OK |  |
| N094 | 1003 | Sec 5.1 | Fraction of LMC average chi2 from K | 99% | 98.76 |  | OK |  |
| N096 | 1004 | Sec 5.1 | SMC chi2 to average, all points (Sec 5.1) | 5.7 | 5.069 | 5.655 | STALE-v21 | Table 2 (same section) has the draft value. |
| N097 | 1004 | Sec 5.1 | SMC fraction of chi2 from dominant point | 46.4% | 53.55 | 46.39 | STALE-v21 |  |
| N099 | 1004 | Sec 5.1 | Fractional error of dominant SMC point | 0.6% | 0.6103 |  | OK |  |
| N098 | 1004 | Sec 5.1 | x of dominant SMC point | 8.55 micron^-1 | 8.546 |  | OK |  |
| N100 | 1005 | Sec 5.1 | SMC chi2 to average, dominant point removed (Sec 5.1) | 3.1 | 2.436 | 3.136 | STALE-v21 |  |
| N104 | 1014 | Fig 5 caption | Calibrated R(V) ranges | 1.68--3.41 |  |  | DEFINITION | Min-max of the photometric R(V) of each sample (SMC 2.00-5.61). Sec 6.3.2 has 'upper and lower' reversed (B8.3). |
| N101 | 1014 | Fig 5 caption | Nominal R(V) of the averages | 3.02; 3.41; 2.76 |  |  | EXTERNAL | G24 / G03. |
| N102 | 1014 | Fig 5 caption | Calibrated R(V) ranges | 2.0--5.6 |  |  | DEFINITION | Min-max of the photometric R(V) of each sample (SMC 2.00-5.61). Sec 6.3.2 has 'upper and lower' reversed (B8.3). |
| N103 | 1014 | Fig 5 caption | Calibrated R(V) ranges | 3.15--3.96 |  |  | DEFINITION | Min-max of the photometric R(V) of each sample (SMC 2.00-5.61). Sec 6.3.2 has 'upper and lower' reversed (B8.3). |
| N160 | 1058 | Sec 5.2 | LMC median RMS, CCM89 MW | 0.41 | 0.409 |  | OK |  |
| N159 | 1058 | Sec 5.2 | LMC median RMS at photometric R(V) | 0.19 | 0.1914 |  | OK |  |
| N162 | 1059 | Sec 5.2 | LMC2 median RMS, CCM89 MW | 0.48 | 0.4814 |  | OK |  |
| N161 | 1059 | Sec 5.2 | LMC2 median RMS | 0.36 | 0.3555 |  | OK |  |
| N165 | 1068 | Sec 5.2 | SMC median red. chi2 (16, Star 9 binned) and count < 2 | 0.79 | 0.7888 |  | OK | Table 5 / fixed_rv_chi2.py. |
| N166 | 1068 | Sec 5.2 | SMC median red. chi2 (16, Star 9 binned) and count < 2 | 12 of 16 | 12 |  | OK | Table 5 / fixed_rv_chi2.py. |
| N167 | 1069 | Sec 5.2 | SMC median red. chi2, CCM89 MW at photometric R(V) (16) | 4.1 | 4.062 |  | OK | Independent of the SMC coefficients. |
| N168 | 1069 | Sec 5.2 | SMC median red. chi2, 13 sightlines | 0.94 | 0.9451 |  | CONFLICT | Rounding: the value rounds up, the draft prints it rounded down. |
| N169 | 1069 | Sec 5.2 | CCM89 MW median red. chi2, same 13 | 4.11 | 4.11 |  | OK | Coincides with the 16-sightline value at 1 dp; not an error. |
| N170 | 1076 | Sec 5.3 | AzV 214 red. chi2 at photometric R(V) | 34.4 | 35.76 | 34.41 | STALE-v21 | Text uses v21; Table 5 (draft) gives the draft value. |
| N172 | 1077 | Sec 5.3 | AzV 214 best-fit R(V) (UV) | 4.03 +- 0.01 | 3.945 | 4.034 | STALE-v21 |  |
| N173 | 1077 | Sec 5.3 | AzV 214 deviation (%) | 56% | 52.22 | 55.64 | STALE-v21 |  |
| N174 | 1078 | Sec 5.3 | SMC 5-398 red. chi2 at photometric R(V) | 0.26 | 0.305 | 0.2633 | STALE-v21 |  |
| N175 | 1080 | Sec 5.3 | Star 9 unbinned best-fit R(V) (bound) | 8 | 8 |  | OK | Fit hits the R(V) = 8 bound. |
| N176 | 1082 | Sec 5.3 | 10 A binning | 10 A | 1.776e-15 |  | OK | Repo Star 9 file = Sandhya's 10 A plain-mean binning of the unbinned curve, to machine precision. AzV 456 file is binned the same way (not re-derived here). |
| N179 | 1082 | Sec 5.3 | Star 9 binned red. chi2 | 0.55 | 0.5427 | 0.5535 | STALE-v21 | 0.55 is the v21 value; draft coefficients give the Table 5 value (chi2_fixed); the text also does not say fixed vs fitted R(V). |
| N177 | 1082 | Sec 5.3 | Star 9 binned best-fit R(V) (UV) | 2.82 +- 0.04 | 2.824 |  | OK |  |
| N181 | 1113 | Fig 6 caption | Fig 6 statistic and binning | 0.15 micron^-1 |  |  | DEFINITION | Matches scripts/residuals.py (16-84 %, bins of +-0.075). |
| N180 | 1113 | Fig 6 caption | Fig 6 statistic and binning | 16th--84th percentile |  |  | DEFINITION | Matches scripts/residuals.py (16-84 %, bins of +-0.075). |
| N182 | 1120 | Sec 5.4 | LMC median residual range (lower end; upper end also matches) | -0.11 to 0.17 | -0.1101 |  | OK |  |
| N184 | 1120 | Sec 5.4 | SMC median residual max above x ~ 7.5 | 0.31 | 0.3115 |  | OK |  |
| N183 | 1120 | Sec 5.4 | SMC median residual range, x <~ 7.5 (upper end) | -0.03 to 0.17 | 0.1535 | 0.1885 | CONFLICT | Neither coefficient set gives the printed upper end (draft 0.15, v21 0.19 with the Fig. 6 sample). |
| N185 | 1123 | Sec 5.4 | LMC2 sightlines with fitted R(V) below photometric | 7 of 8 | 7 |  | OK |  |
| N186 | 1125 | Sec 5.4 | CCM two-step regression method numbers | about 3 |  |  | UNVERIFIED | No code for the CCM-method fit in the repo or task-01-03 record (TASK-03 E10 'ASK SANDHYA'). T6.3 will recompute. |
| N187 | 1127 | Sec 5.4 | LMC2 median offset of recovered R(V) | around 8% | -8.282 |  | OK | Median signed d_uv (negative = below). |
| N188 | 1137 | Sec 5.5 | Delta_R range, optical-NIR fits, all families | 6%--8% | 5.997 |  | OK | Range of dR_opt over the three families (LMC2 lowest, SMC highest). |
| N189 | 1138 | Sec 5.5 | LMC within 10 %, optical-NIR | 8 of 9 | 8 |  | OK |  |
| N191 | 1138 | Sec 5.5 | LMC2 within 10 %, optical-NIR | 6 of 8 | 6 |  | OK |  |
| N192 | 1138 | Sec 5.5 | LMC2 within 10 %, UV | 4 of 8 | 4 |  | OK |  |
| N190 | 1138 | Sec 5.5 | LMC within 10 %, UV | 6 of 9 | 6 |  | OK |  |
| N193 | 1139 | Sec 5.5 | SMC within 10 %, UV | 11 of 16 | 11 |  | OK |  |
| N194 | 1139 | Sec 5.5 | SMC within 10 %, optical-NIR | 10 of 16 | 10 |  | OK |  |
| N196 | 1151 | Sec 5.5 | SMC Delta_R optical-NIR | 8% | 7.903 |  | OK | Rounded to integer percent. |
| N195 | 1151 | Sec 5.5 | SMC Delta_R UV (Sec 5.5) | 4.6% | 3.793 | 4.642 | STALE-v21 | Sec 5.5 still quotes the manual-coefficient value. |
| N197 | 1153 | Sec 5.5 | LMC Delta_R UV | 6% | 5.989 |  | OK |  |
| N198 | 1153 | Sec 5.5 | LMC Delta_R optical-NIR | 7% | 7.083 |  | OK |  |
| N200 | 1154 | Sec 5.5 | LMC2 Delta_R UV (Sec 5.5, integer) | 10% | 10.28 |  | OK |  |
| N199 | 1154 | Sec 5.5 | LMC2 Delta_R optical-NIR | 6% | 5.997 |  | OK |  |
| N201 | 1169 | Fig 7 caption | Fig 7 fit ranges | 0.455 <= x <= 3.3 micron^-1 |  |  | CONFLICT | Code: optical-NIR fit uses x < 3.0 (not <= 3.3); UV fit uses all x > 3.3 (SMC to 8.17, LMC/LMC2 to 8.65), not x < 8. |
| N202 | 1169 | Fig 7 caption | Fig 7 fit ranges | 3.3 < x < 8 micron^-1 |  |  | CONFLICT | Code: optical-NIR fit uses x < 3.0 (not <= 3.3); UV fit uses all x > 3.3 (SMC to 8.17, LMC/LMC2 to 8.65), not x < 8. |
| N203 | 1169 | Fig 7 caption | Fig 7 band 10 % | 10% |  |  | DEFINITION | Matches scripts/rv_recovery.py. |
| N204 | 1169 | Fig 7 caption | SMC sightlines with J | 5 | 5 |  | OK | Of 15; Star 9 (HST bands) separately. |
| N205 | 1176 | Sec 5.6 | 14 of 16 SMC sightlines described | 14 of 16 |  |  | DEFINITION | Judgement (AzV 214 and SMC 5-398 are the failures). |
| N206 | 1177 | Sec 5.6 | 16 of 32 G24 sightlines | 16 of 32 |  |  | EXTERNAL | G24 classification. |
| N212 | 1206 | Sec 5.6 | LMC scatter width x = 4 / 8 | 1.14 | 1.138 |  | OK | 84-16 percentile width. |
| N210 | 1206 | Sec 5.6 | LMC2 scatter width x = 4 / 8 | 0.36 | 0.3629 |  | OK |  |
| N213 | 1206 | Sec 5.6 | LMC2 scatter width x = 4 / 8 | 0.84 | 0.8384 |  | OK |  |
| N208 | 1206 | Sec 5.6 | SMC scatter width x = 4 / x = 8 (Sec 5.6) | 0.20 | 0.2353 | 0.204 | STALE-v21 | Matches v21 coefficients with Star 9 also excluded; Fig. 6 and Table 4 use the draft coefficients without that exclusion. |
| N211 | 1206 | Sec 5.6 | SMC scatter width x = 4 / x = 8 (Sec 5.6) | 0.72 | 0.5565 | 0.7155 | STALE-v21 | Matches v21 coefficients with Star 9 also excluded; Fig. 6 and Table 4 use the draft coefficients without that exclusion. |
| N209 | 1206 | Sec 5.6 | LMC scatter width x = 4 / 8 | 0.22 | 0.2186 |  | OK | 84-16 percentile width. |
| N217 | 1334 | Sec 6.2 | AzV 456 LMC2 residual feature at x ~ 5.4 | x ~ 5.4 micron^-1 |  |  | DEFINITION | Figure reading; not quantified. |
| N214 | 1334 | Sec 6.2 | AzV 456, LMC2 fit (R(V); chi2) | 2.37 | 2.372 |  | OK |  |
| N216 | 1334 | Sec 6.2 | AzV 456, LMC2 fit (R(V); chi2) | 1.6 | 1.608 |  | OK |  |
| N221 | 1339 | Fig 8 caption | AzV 456 LMC2 residual feature at x ~ 5.4 | x ~ 5.4 micron^-1 |  |  | DEFINITION | Figure reading; not quantified. |
| N218 | 1339 | Fig 8 caption | 10 A binning | 10 A | 1.776e-15 |  | OK | Repo Star 9 file = Sandhya's 10 A plain-mean binning of the unbinned curve, to machine precision. AzV 456 file is binned the same way (not re-derived here). |
| N219 | 1339 | Fig 8 caption | AzV 456, LMC2 fit (R(V); chi2) | 1.6 | 1.608 |  | OK |  |
| N230 | 1383 | Sec 6.3.1 | Validity limit x <= 8 (1250 A) | 0.455 <= x <= 8 micron^-1 |  |  | CONFLICT | Text says 8; README and model X_RANGE say 8.7; SMC data stop at 8.08-8.17. Decide in B3/T3.6. |
| N231 | 1387 | Sec 6.3.2 | SMC scatter, Sec 6.3.2 | 0.10 | 0.1177 |  | CONFLICT | Half of the stale Sec 5.6 widths, but cites Table 4, whose values (draft half-widths) differ. One statistic needed everywhere (T8.4). |
| N232 | 1387 | Sec 6.3.2 | SMC scatter, Sec 6.3.2 | 0.36 | 0.2782 |  | CONFLICT | Half of the stale Sec 5.6 widths, but cites Table 4, whose values (draft half-widths) differ. One statistic needed everywhere (T8.4). |
| N235 | 1390 | Sec 6.3.2 | LMC2 Delta_R LOO, automated | 10.1% | 10.06 |  | OK |  |
| N233 | 1390 | Sec 6.3.2 | SMC Delta_R LOO, automated | 4.6% | 4.638 |  | OK | Task-01 LOO; coincides with the v21 in-sample value at 1 dp. |
| N234 | 1390 | Sec 6.3.2 | LMC Delta_R LOO, automated | 5.3% | 5.345 |  | OK |  |
| N237 | 1393 | Sec 6.3.2 | Far-UV difference at x = 8, alternative vs adopted SMC coefficients | up to 12.5% | 6.019 |  | STALE-v21 | Computed against the v21 coefficients (task-03); the adopted SMC set has since changed, so the comparison must be redone (T3/T6). |
| N236 | 1393 | Sec 6.3.2 | Far-UV difference at x = 8, alternative vs adopted SMC coefficients | about 6% | 6.019 |  | STALE-v21 | Computed against the v21 coefficients (task-03); the adopted SMC set has since changed, so the comparison must be redone (T3/T6). |
| N238 | 1393 | Sec 6.3.2 | Calibrated R(V) ranges | 2 and 5.6 |  |  | DEFINITION | Min-max of the photometric R(V) of each sample (SMC 2.00-5.61). Sec 6.3.2 has 'upper and lower' reversed (B8.3). |
| N239 | 1394 | Sec 6.3.2 | Far-UV difference at x = 8, alternative vs adopted SMC coefficients | about 10% | 6.019 |  | STALE-v21 | Computed against the v21 coefficients (task-03); the adopted SMC set has since changed, so the comparison must be redone (T3/T6). |
| N241 | 1424 | Table 4 (row Calibration; col LMC) | Table 4 sample sizes, nominal R(V), ranges | 9 |  |  | DEFINITION | As for the text (LMC 9 vs G03's 10: C7). |
| N242 | 1424 | Table 4 (row Calibration; col LMC2) | Table 4 sample sizes, nominal R(V), ranges | 8 |  |  | DEFINITION | As for the text (LMC 9 vs G03's 10: C7). |
| N240 | 1424 | Table 4 (row Calibration; col SMC) | Table 4 sample sizes, nominal R(V), ranges | 16 |  |  | DEFINITION | As for the text (LMC 9 vs G03's 10: C7). |
| N241 | 1424 | Table 4 (row Calibration; col LMC) | LMC sample size 9 | 9 | see T2 |  | CONFLICT | G03 LMC average has 10; Sk -69 206 omitted without explanation (its digitised curve is offset from G03's FM90 fit, T2.4/T2.8). Decision C7. |
| N245 | 1425 | Table 4 (row Photometric R(V); col LMC2) | Table 4 sample sizes, nominal R(V), ranges | 2.76 |  |  | DEFINITION | As for the text (LMC 9 vs G03's 10: C7). |
| N243 | 1425 | Table 4 (row Photometric R(V); col SMC) | Table 4 sample sizes, nominal R(V), ranges | 3.02 |  |  | DEFINITION | As for the text (LMC 9 vs G03's 10: C7). |
| N244 | 1425 | Table 4 (row Photometric R(V); col LMC) | Table 4 sample sizes, nominal R(V), ranges | 3.41 |  |  | DEFINITION | As for the text (LMC 9 vs G03's 10: C7). |
| N246 | 1426 | Table 4 (row R(V) range; col SMC) | Table 4 sample sizes, nominal R(V), ranges | 2.0--5.6 |  |  | DEFINITION | As for the text (LMC 9 vs G03's 10: C7). |
| N247 | 1426 | Table 4 (row R(V) range; col LMC) | Table 4 sample sizes, nominal R(V), ranges | 3.15--3.96 |  |  | DEFINITION | As for the text (LMC 9 vs G03's 10: C7). |
| N248 | 1426 | Table 4 (row R(V) range; col LMC2) | Table 4 sample sizes, nominal R(V), ranges | 1.68--3.41 |  |  | DEFINITION | As for the text (LMC 9 vs G03's 10: C7). |
| N250 | 1427 | Table 4 (row Validity in x; all) | Table 4 validity in x | 0.3--0.455 micron^-1 |  |  | CONFLICT | See N001/N002: SMC data stop at x = 8.08-8.17; below J the SMC is CCM-only. |
| N249 | 1427 | Table 4 (row Validity in x; all) | Table 4 validity in x | 0.455--8 micron^-1 |  |  | CONFLICT | See N001/N002: SMC data stop at x = 8.08-8.17; below J the SMC is CCM-only. |
| N253 | 1429 | Table 4 (row Scatter x=4; col LMC2) | Table 4 LMC2 scatter x = 4 / 8 | 0.18 | 0.1815 |  | OK |  |
| N251 | 1429 | Table 4 (row Scatter x=4; col SMC) | Table 4 SMC scatter x = 4 / 8 (half-width) | 0.12 | 0.1177 |  | OK | Half of the 16-84 width; statistic not named in the table (T8.4). |
| N252 | 1429 | Table 4 (row Scatter x=4; col LMC) | Table 4 LMC scatter x = 4 / 8 | 0.11 | 0.1093 |  | OK |  |
| N256 | 1430 | Table 4 (row Scatter x=8; col LMC2) | Table 4 LMC2 scatter x = 4 / 8 | 0.42 | 0.4192 |  | OK |  |
| N255 | 1430 | Table 4 (row Scatter x=8; col LMC) | Table 4 LMC scatter x = 4 / 8 | 0.57 | 0.5689 |  | OK |  |
| N254 | 1430 | Table 4 (row Scatter x=8; col SMC) | Table 4 SMC scatter x = 4 / 8 (half-width) | 0.28 | 0.2782 |  | OK | Half of the 16-84 width; statistic not named in the table (T8.4). |
| N257 | 1431 | Table 4 (row Far UV x=8 R(V) near limits; col SMC) | Table 4 far-UV +-10 % near R(V) limits | +-10% | 12.52 |  | STALE-v21 | From the task-03 comparison against the v21 coefficients (see N236-N239). |
| N258 | 1432 | Table 4 (row Known problems; col LMC2) | Table 4 LMC2 ~8 % low | ~8% low | -8.282 |  | OK |  |
| N260 | 1444 | Sec 7 | Long-wavelength validity end 2.2 micron (K) | 2.2 micron (K band) | 0 |  | CONFLICT | No SMC calibrating sightline keeps H or K after the 30 % cut and only 5 keep J; beyond J the SMC curve is CCM, not calibrated (B2/B6). |
| N259 | 1444 | Sec 7 | Validity limit x <= 8 (1250 A) | 1250 A (x = 8 micron^-1) |  |  | CONFLICT | Text says 8; README and model X_RANGE say 8.7; SMC data stop at 8.08-8.17. Decide in B3/T3.6. |
| N266 | 1453 | Sec 7 item 1 | LMC best-fit R(V) to average | 3.29 | 3.29 |  | OK |  |
| N262 | 1453 | Sec 7 item 1 | SMC best-fit R(V) to average | 3.03 | 3.028 |  | OK |  |
| N261 | 1453 | Sec 7 item 1 | Max |best-fit - nominal| R(V) | within 0.12 | 0.1205 |  | OK | Set by the LMC. |
| N264 | 1453 | Sec 7 item 1 | LMC2 best-fit R(V) to average | 2.75 | 2.753 |  | OK |  |
| N271 | 1457 | Sec 7 item 2 | SMC median red. chi2, CCM89 MW at photometric R(V) (16) | 4.1 | 4.062 |  | OK | Independent of the SMC coefficients. |
| N268 | 1457 | Sec 7 item 2 | Sample sizes SMC 16, LMC2 8 | 16 |  |  | DEFINITION | Match the repo data (SMC 16, LMC2 8 after excluding Sk -69 256). |
| N270 | 1457 | Sec 7 item 2 | SMC median red. chi2 and count < 2 (Summary item 2) | 13 of 16 | 12 | 13 | STALE-v21 | Summary still quotes the v21 (manual) SMC coefficients; v21 also gives the count 13 of 16, the draft coefficients give 12. |
| N269 | 1457 | Sec 7 item 2 | SMC median red. chi2 and count < 2 (Summary item 2) | 0.72 | 0.7888 | 0.7174 | STALE-v21 | Summary still quotes the v21 (manual) SMC coefficients; v21 also gives the count 13 of 16, the draft coefficients give 12. |
| N272 | 1466 | Sec 7 item 3 | LMC2 median offset of recovered R(V) | about 8 per cent below | -8.282 |  | OK | Median signed d_uv (negative = below). |
| N273 | 1471 | Sec 7 item 5 | Scatter growth x = 4 -> 8 | two to five | 5.205 |  | OK | SMC 2.4, LMC 5.2, LMC2 2.3 (draft coefficients). |
| N274 | 1471 | Sec 7 item 5 | High-R(V) end of SMC calibration: 'a single sightline' | 1 (a single sightline) |  |  | CONFLICT | Three sightlines have R(V) > 4.8 (AzV 218, SMC 5-3739, BBB 280). |
| N275 | 1474 | Sec 7 item 6 | Sightlines needed for LMC R(V) dependence | about 170 | 169.2 |  | OK | Task-01 follow-up F2; not in Appendix A (B7(vi)). |
| N541 | 1650 | App A | LMC Delta_R LOO, trade-off | 5.5% | 5.52 |  | OK |  |
| N540 | 1650 | App A | kappa (lambda*) LMC, LMC2 | 0.003 | 0.003 |  | OK |  |
| N543 | 1651 | App A | LMC2 Delta_R, trade-off | 8.2% | 8.18 |  | MISLABEL | This is the nested leave-one-out (out-of-sample) value; Sec 4 calls it in-sample. |
| N544 | 1651 | App A | LMC2 chi2, manual | 0.090 | 0.09048 |  | OK | Task-01 definition; Table 2's chi2_UV (different dof/range) is the other value. |
| N542 | 1651 | App A | kappa (lambda*) LMC, LMC2 | 1 | 1 |  | OK |  |
| N545 | 1651 | App A | LMC2 chi2, trade-off | 0.143 | 0.143 |  | OK |  |
| N546 | 1653 | App A | SMC kappa grid | six values / eight steps |  |  | CONFLICT | Task-01 lambda scan used 8 values {0, 0.01, 0.03, 0.1, 0.3, 1, 3, 10}; the text says 'six values ... eight logarithmically spaced steps from 0 to 10'. |
| N547 | 1653 | App A | SMC kappa grid | 0 to 10 |  |  | CONFLICT | Task-01 lambda scan used 8 values {0, 0.01, 0.03, 0.1, 0.3, 1, 3, 10}; the text says 'six values ... eight logarithmically spaced steps from 0 to 10'. |
| N550 | 1655 | App A | SMC Delta_R LOO, trade-off range | 4.5--4.9% | 4.541 |  | OK | Min; max is ledger M11. |
| N548 | 1655 | App A | SMC chi2 to average, trade-off alternatives | 1.97--2.06 | 1.972 |  | OK | Task-01 lambda scan (min; max is ledger M08). |
| N549 | 1655 | App A | SMC chi2 to average, adopted (App A) | 3.07 | 2.069 | 3.069 | STALE-v21 | Task-01 definition, v21 coefficients; App A calls them 'adopted', but the adopted set is now the automated one. |
| N552 | 1676 | Fig A3 caption (fig:smc_slines) | Fig A3 shows 15 of 16 SMC sightlines | 15 of 16 |  |  | CONFLICT | Figure omits one calibrating sightline (MR12 Star 9, as noted in TASK-03); regenerate in T8. |
