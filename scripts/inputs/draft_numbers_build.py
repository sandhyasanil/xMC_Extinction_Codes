import csv, re, sys
TEX = "/home/vikram/dust/revision_inputs/draft_20261030/mnras_template.tex"
OUT = "/tmp/claude-1000/-home-vikram-dust/60f4506b-f5fb-402d-8f3d-64f7d552c893/scratchpad/draft_numbers.csv"
L = open(TEX).read().split("\n")
def ln(n): return L[n-1]

# (line, location, quantity, value, context, check_token)
P = [
# Abstract
(115,"Abstract","Validity range short-wavelength end of prescriptions (this work)","1250 A","extending from 1250 A to 2.2 micron with R(V) as a free parameter","1250"),
(115,"Abstract","Validity range long-wavelength end of prescriptions (this work)","2.2 micron","extending from 1250 A to 2.2 micron","2.2"),
(115,"Abstract","Number of SMC calibration sightlines","16","photometric R(V) of 16 SMC; 9 LMC and 8 LMC2 sightlines","16 SMC"),
(115,"Abstract","Number of LMC calibration sightlines","9","16 SMC; 9 LMC and 8 LMC2 sightlines","9 LMC"),
(115,"Abstract","Number of LMC2 calibration sightlines","8","9 LMC and 8 LMC2 sightlines","8 LMC2"),
(115,"Abstract","SMC median reduced chi2 over sightlines at photometric R(V); this work (Star 9 treatment unstated)","0.9","SMC functional form can reproduce ... with a median reduced chi2 of 0.9","0.9"),
(115,"Abstract","SMC median reduced chi2 over sightlines at photometric R(V); CCM89 Milky Way null model","4.1","as opposed to a median reduced chi2 of 4.1 when using the CCM89 Milky Way curve","4.1"),
(115,"Abstract","SMC Delta_R (median abs R(V) deviation); UV-only fit; this work (in-sample)","3.8%","R(V) fitted to the UV extinction alone; median absolute deviation of 3.8% in the SMC","3.8"),
(115,"Abstract","LMC Delta_R; UV-only fit; this work (in-sample)","6.0%","6.0% in the LMC","6.0"),
(115,"Abstract","LMC2 Delta_R; UV-only fit; this work (in-sample)","10.3%","10.3% in the LMC2","10.3"),
# Intro (external sample counts)
(257,"Sec 1","[external] G24 SMC sightlines with reliable curves / total measured","22 of 32","From the 22 SMC sightlines with reliable curves (of 32 measured) Gordon24 find","22"),
# Data
(525,"Sec 2","[external] Total G24 SMC sightlines","32","The data consist of extinction along 32 sightlines within the SMC","32"),
(526,"Sec 2","[external] G24 SMC steep-UV / negligible-bump sightlines","16","16 have steep UV slopes with a negligible bump","16"),
(526,"Sec 2","[external] G24 SMC significant-bump sightlines","4","4 have a shallow UV slope with a significant bump","4 have"),
(526,"Sec 2","[external] G24 SMC flat-UV sightlines","2","2 have a flat UV extinction with a weak or absent UV bump","2 have"),
(526,"Sec 2","[external] G24 SMC unreliable (low E(B-V)) sightlines","10","10 are categorised as unreliable because they have low E(B-V)","10 are"),
(536,"Sec 2","Data quality cut: max fractional uncertainty retained (method threshold)","30%","removing data with uncertainties higher than 30%","30"),
(537,"Sec 2","Fraction of MR12 Star 9 data points removed by 30% cut","90%","this cut removes 90% of the data points","90"),
(537,"Sec 2","Quality cut used for MR12 Star 9 instead","100%","for this sightline we use a 100% cut","100"),
(537,"Sec 2","MR12 Star 9 binning resolution","10 A","bin the data to a resolution of 10 A","10"),
(538,"Sec 2","MR12 Star 9 low-extinction points fractional error","<5%","lower values of extinction having very small (<5%) errors","5"),
(540,"Sec 2","Position of Lyman-alpha dip removed from SMC data","x ~ 8.22 micron^-1","sharp dip at x ~ 8.22 due to the Lyman alpha emission line; these points were also removed","8.22"),
(556,"Sec 2","Mean residual digitised LMC data minus G03 FM90 fits (x>3)","-0.001","gives a mean residual of -0.001 in the LMC data","-0.001"),
(556,"Sec 2","Mean residual digitised LMC2 data minus G03 FM90 fits (x>3)","0.008","and 0.008 in the LMC2 data","0.008"),
(560,"Sec 2","Approx. number of UV data points per digitised LMC/LMC2 sightline","~100","there are about 100 data points compared to only 6 optical-NIR points","100"),
(560,"Sec 2","Number of optical-NIR points per digitised LMC/LMC2 sightline","6","compared to only 6 optical-NIR points","6"),
(565,"Sec 2","[external] G03 Table 4 LMC K-band average A/A(V) (x=0.455)","0.030","LMC K-band and LMC2 H-band average extinctions are given as 0.030 and 0.097","0.030"),
(565,"Sec 2","[external] G03 Table 4 LMC2 H-band average A/A(V) (x=0.606)","0.097","given as 0.030 and 0.097 respectively","0.097"),
(565,"Sec 2","[external] dust_extinction package LMC K-band average","0.100","corresponding averages in the dust_extinctions package are 0.100 and 0.150","0.100"),
(565,"Sec 2","[external] dust_extinction package LMC2 H-band average","0.150","are 0.100 and 0.150","0.150"),
(566,"Sec 2","LMC K-band average recomputed from G03 Tables 1-2 (this work)","0.094 +- 0.027","Calculating the averages from Tables 1 and 2 of Gordon03 also come to be 0.094 +- 0.027","0.094"),
(566,"Sec 2","LMC2 H-band average recomputed from G03 Tables 1-2 (this work)","0.150 +- 0.045","and 0.150 +- 0.045","0.045"),
(567,"Sec 2","Fraction of LMC average reduced chi2 from K-band point","99%","contribute to 99% and 49% of the reduced chi2","99"),
(567,"Sec 2","Fraction of LMC2 average reduced chi2 from H-band point","49%","contribute to 99% and 49% of the reduced chi2","49"),
(568,"Sec 2","Number of LMC sightlines","9","There are 9 LMC and 9 LMC2 sightlines","9 LMC"),
(568,"Sec 2","Number of LMC2 sightlines (before exclusion)","9","There are 9 LMC and 9 LMC2 sightlines","9 LMC2"),
(571,"Sec 2","[external] Photometric R(V) of excluded Sk -69 256 (G03)","0.64","has an extremely low R(V) of 0.64","0.64"),
(571,"Sec 2","Number of LMC2 sightlines used after exclusion","8","leaving us with 8 sightlines in the LMC2","8 sight"),
# Sec 3
(688,"Sec 3","Reduced chi2 of CCM89 optical-NIR to SMC average at photometric R(V) (no free params)","0.85","obtained a reduced chi2 of 0.85 for the SMC and 4.3 for the LMC2","0.85"),
(688,"Sec 3","Reduced chi2 of CCM89 optical-NIR to LMC2 average at photometric R(V)","4.3","0.85 for the SMC and 4.3 for the LMC2 at their respective R(V) values","4.3"),
(688,"Sec 3","Reduced chi2 of CCM89 optical-NIR to LMC average incl. K-band (G03 Table 4)","145","LMC extinction initially returned a high reduced chi2 of 145 due to a K band data point","145"),
(688,"Sec 3","[external] LMC average K-band A/A(V) (G03)","0.030 +- 0.003","K band data point with an extinction of 0.030 +- 0.003","0.030"),
(689,"Sec 3","Reduced chi2 of CCM89 optical-NIR to dust_extinction LMC average","91","we also get a high reduced chi2 of 91 for the optical-NIR LMC extinction when using dust_extinction","91"),
(690,"Sec 3","Reduced chi2 of CCM89 optical-NIR to LMC average without K-band point","1.6","Removing this point results in an improved reduced chi2 of 1.6","1.6"),
(728,"Sec 3","x range of data used during fitting (upper end)","8 <= x <= 9 micron^-1","While developing the fit we use data with 8 <= x <= 9","9"),
(728,"Sec 3","Recommended upper validity limit in x","x <= 8 micron^-1","we provide a limit of x <= 8 in the above equations","8"),
# Sec 4
(752,"Sec 4","CCM optical a(x) at x=3.3 (continuity value)","0.66208","the CCM optical polynomials give a(3.3) = 0.66208 and b(3.3) = 3.53402","0.66208"),
(752,"Sec 4","CCM optical b(x) at x=3.3 (continuity value)","3.53402","a(3.3) = 0.66208 and b(3.3) = 3.53402","3.53402"),
(756,"Sec 4","Continuity tolerance verified after rounding a1/b1 to 4 d.p.","1e-4","after verifying that continuity holds to better than 10^-4","10^{-4}"),
(762,"Sec 4","[external] CCM89 bump centres in a(x) and b(x)","4.67 and 4.62 micron^-1","CCM89 who used different centres (4.67 and 4.62)","4.67"),
(762,"Sec 4","[external] CCM89 bump widths in a(x) and b(x)","0.341 and 0.263","and widths (gamma = 0.341 and 0.263)","0.341"),
(764,"Sec 4","Free coefficients saved by single bump centre/width","3","the simpler form which has three fewer free coefficients","three"),
(765,"Sec 4","[external] Range of G03 LMC/LMC2 sightline bump centres","4.36 to 4.72 micron^-1","bump centres of the individual sightlines lie between 4.36 and 4.72","4.36"),
(765,"Sec 4","Max fractional offset of G03 bump centres from 4.6","about 5%","within about 5% of 4.6","5"),
(766,"Sec 4","SMC a3 and b3 magnitude (text claim referencing Table 1)","about 0.007","a3 and b3 are both about 0.007 (see Table 1)","0.007"),
(766,"Sec 4","SMC bump contribution to A/A(V) at 2175 A at R(V)=3.02","0.13","at R(V) = 3.02 the bump contributes 0.13 to the extinction at 2175 A","0.13"),
(766,"Sec 4","SMC bump fractional contribution at 2175 A","about 5%","about 5% higher than what the extinction there would be without it","5"),
(777,"Sec 4","Number of free UV coefficients; SMC","9","the UV segment has 9 free coefficients for the SMC","9"),
(777,"Sec 4","Number of free UV coefficients; LMC and LMC2","7","and 7 for the LMC and LMC2","7"),
(780,"Sec 4","R(V) fit bounds (all fits)","1 to 8","we allow R(V) to vary between 1 and 8","8"),
(791,"Sec 4","LMC / LMC2 sample sizes","9 and 8","in the LMC and LMC2 with 9 and 8 sightlines respectively","9 and 8"),
(792,"Sec 4","LMC sightline photometric R(V) span","3.15--3.96","LMC sightlines have a short R(V) span of 3.15--3.96","3.15"),
(792,"Sec 4","LMC R(V) span relative to typical photometric R(V) uncertainty","two to three times","only two to three times the typical uncertainty of an individual photometric R(V)","two to three"),
(794,"Sec 4","1/R(V) of LMC2 leverage sightline (named Sk -69 265)","~0.6","slope largely set by a single sightline Sk -69 265 at 1/R(V) ~ 0.6","0.6"),
(797,"Sec 4","R(V) at which CCM-method LMC2 curve matches LMC2 average","~3","lies above the average at the nominal R(V) of 2.76 and matches it only at R(V) ~ 3","3"),
(800,"Sec 4","x above which CCM-method SMC curve deviates from average","x >~ 7 micron^-1","with a slight deviation only at x >~ 7","7"),
(800,"Sec 4","SMC median reduced chi2 over sightlines at photometric R(V); CCM-method coefficients","0.8","reproduces sightlines with a median reduced chi2 of 0.8","0.8"),
(801,"Sec 4","SMC reduced chi2 to average; UV-only; CCM-method coefficients","37","a reduced chi2 of 37 when fitting only the UV segment of the curve","37"),
(870,"Sec 4","Nominal R(V) of averages used for average fits (SMC; LMC; LMC2)","3.02; 3.41; 2.76","at its nominal R(V) (3.02 for the SMC; 3.41 for the LMC and 2.76 for the LMC2)","3.02"),
(881,"Sec 4","Number of random seeds in differential_evolution","5","with five fixed random seeds","five"),
(885,"Sec 4","Chi2 tolerance for automated approach 1","within 5% of minimum","Among all the solutions with a reduced chi2 within 5% of this minimum","5"),
(887,"Sec 4","SMC reduced chi2 to UV average; automated approach 1 (adopted)","2.4","The reduced chi2 obtained using this method is 2.4 compared to 3.1 obtained using the manual method","2.4"),
(887,"Sec 4","SMC reduced chi2 to UV average; manual coefficients","3.1","compared to 3.1 obtained using the manual method","3.1"),
(887,"Sec 4","SMC Delta_R in-sample; automated approach 1 (adopted)","3.8%","and a Delta_R of 3.8% compared to 4.6% using the manual approach","3.8"),
(887,"Sec 4","SMC Delta_R in-sample; manual coefficients","4.6%","compared to 4.6% using the manual approach","4.6"),
(889,"Sec 4","LMC Delta_R in-sample; manual coefficients","6%","it lowers the Delta_R from 6% to 5%","6"),
(889,"Sec 4","LMC Delta_R in-sample; automated approach 1","5%","lowers the Delta_R from 6% to 5%","5"),
(890,"Sec 4","LMC2 reduced chi2 to average; automated approach 1","0.07","reduced chi2 values of 0.07 and 0.09 ... respectively","0.07"),
(890,"Sec 4","LMC2 reduced chi2 to average; manual coefficients","0.09","reduced chi2 values of 0.07 and 0.09","0.09"),
(890,"Sec 4","LMC2 Delta_R in-sample; automated approach 1","10.1%","Delta_R of 10.1% and 10.3% respectively","10.1"),
(890,"Sec 4","LMC2 Delta_R in-sample; manual coefficients","10.3%","Delta_R of 10.1% and 10.3% respectively","10.3"),
(895,"Sec 4","LMC2 Delta_R; trade-off approach 2 (in-sample unless stated)","8.2%","yields coefficients that reduce Delta_R to 8.2%","8.2"),
(895,"Sec 4","LMC2 reduced chi2 to average; trade-off approach 2","0.143","at the cost of a higher reduced chi2 of 0.143","0.143"),
(902,"Sec 4","SMC Delta_R leave-one-out; automated approach 1","4.6%","first approach gives an out-of-sample Delta_R of 4.6% in the SMC","4.6"),
(902,"Sec 4","LMC Delta_R leave-one-out; automated approach 1","5.3%","5.3% in the LMC","5.3"),
(902,"Sec 4","SMC Delta_R leave-one-out; trade-off approach 2","4.5--4.9%","the second approach gives between 4.5--4.9% in the SMC","4.5"),
(902,"Sec 4","LMC Delta_R leave-one-out; trade-off approach 2","5.5%","5.5% in the LMC","5.5"),
(903,"Sec 4","LMC2 Delta_R leave-one-out; automated approach 1","10.1%","leave-one-out Delta_R ... 10.1% using the first approach","10.1"),
(903,"Sec 4","LMC2 Delta_R leave-one-out; trade-off approach 2","8.1%","and 8.1% using the second approach","8.1"),
# Sec 5.1
(995,"Sec 5.1","Fractional difference best-fit vs photometric R(V) of average; SMC and LMC2","within 0.4%","functional form returns an R(V) value consistent to within 0.4% of the photometric R(V)","0.4"),
(996,"Sec 5.1","Fractional difference best-fit vs photometric R(V) of average; LMC","about 4%","LMC extinction has a higher Delta_R of about 4%","4"),
(997,"Sec 5.1","LMC best-fit R(V) to average without K-band point","3.41 +- 0.03","Refitting without this point returns an R(V) value of 3.41 +- 0.03","3.41"),
(1001,"Sec 5.1","LMC reduced chi2 to average (all points) at photometric R(V)","33.6","we obtain a reduced chi2 of 33.6","33.6"),
(1003,"Sec 5.1","Fraction of LMC average chi2 from K-band point","99%","This point contributes to 99% of the reduced chi2","99"),
(1003,"Sec 5.1","LMC reduced chi2 to average without K-band point","0.43","removing it results in a much improved value of 0.43","0.43"),
(1004,"Sec 5.1","SMC reduced chi2 to average (all points) at photometric R(V)","5.7","fitting the functional form to the data returns a reduced chi2 of 5.7","5.7"),
(1004,"Sec 5.1","Fraction of SMC average chi2 from single point","46.4%","with 46.4% of the contribution ... from the data point at x = 8.55","46.4"),
(1004,"Sec 5.1","x of dominant SMC chi2 point","8.55 micron^-1","the data point at x = 8.55","8.55"),
(1004,"Sec 5.1","Fractional error of dominant SMC point","0.6%","with a small error of 0.6%","0.6"),
(1005,"Sec 5.1","SMC reduced chi2 to average with dominant point removed","3.1","Removing this data point results in an improved reduced chi2 of 3.1","3.1"),
(1014,"Fig 5 caption","R(V) reproducing published averages (SMC; LMC; LMC2)","3.02; 3.41; 2.76","at the R(V) that reproduce each of the published average extinctions: 3.02; 3.41 and 2.76","3.02"),
(1014,"Fig 5 caption","SMC calibrating-sample R(V) range","2.0--5.6","2.0--5.6 for the SMC","2.0--5.6"),
(1014,"Fig 5 caption","LMC calibrating-sample R(V) range","3.15--3.96","3.15--3.96 for the LMC","3.15"),
(1014,"Fig 5 caption","LMC2 calibrating-sample R(V) range","1.68--3.41","1.68--3.41 for the LMC2","1.68"),
]
P2 = [
# Sec 5.2
(1058,"Sec 5.2","LMC median RMS residual over sightlines at photometric R(V); this work","0.19","The median RMS residual for the LMC sightlines is 0.19","0.19"),
(1058,"Sec 5.2","LMC median RMS residual; CCM89 Milky Way null","0.41","compared to 0.41 obtained using the Milky Way curve","0.41"),
(1059,"Sec 5.2","LMC2 median RMS residual at photometric R(V); this work","0.36","For the LMC2 sightlines the median RMS residual is 0.36","0.36"),
(1059,"Sec 5.2","LMC2 median RMS residual; CCM89 Milky Way null","0.48","compared to the Milky Way RMS residual of 0.48","0.48"),
(1064,"Sec 5.2","[external] LMC2 sightline FM90 bump width gamma range (G03)","0.54 to 1.9 micron^-1","UV bump width varies between 0.54 and 1.9","0.54"),
(1064,"Sec 5.2","[external] LMC2 sightline FM90 c4 range (G03)","-0.3 to 0.4","FUV rise varies between -0.3 and 0.4","0.4"),
(1068,"Sec 5.2","SMC median reduced chi2 over 16 sightlines at photometric R(V); this work; Star 9 binned","0.79","SMC functional form performs well with a median reduced chi2 of 0.79","0.79"),
(1068,"Sec 5.2","SMC sightlines with reduced chi2 < 2 at photometric R(V); this work; Star 9 binned","12 of 16","with 12 of the 16 sightlines having a reduced chi2 below 2 (MR Star 9 binned)","12 of"),
(1069,"Sec 5.2","SMC median reduced chi2 at photometric R(V); CCM89 Milky Way; 16 sightlines","4.1","The CCM Milky Way extinction curve by contrast gives a reduced chi2 of 4.1","4.1"),
(1069,"Sec 5.2","SMC median reduced chi2 at photometric R(V); this work; excl. AzV 214; SMC 5-398; MR12 Star 9 (13 sightlines)","0.94","Excluding AzV 214; SMC 5-398 and MR12 Star 9 the median reduced chi2 ... is 0.94","0.94"),
(1069,"Sec 5.2","SMC median reduced chi2 at photometric R(V); CCM89 MW; same 13 sightlines","4.11","compared to 4.11 in the CCM Milky Way curve","4.11"),
# Sec 5.3
(1076,"Sec 5.3","AzV 214 reduced chi2 at photometric R(V); this work","34.4","AzV 214 has a reduced chi2 of 34.4 at its photometric R(V)","34.4"),
(1076,"Sec 5.3","[external] AzV 214 photometric R(V) (G24)","2.59 +- 0.25","at its photometric R(V) of 2.59 +- 0.25","2.59"),
(1077,"Sec 5.3","AzV 214 best-fit R(V); this work (fit range unstated)","4.03 +- 0.01","The best-fit R(V) of this sightline is 4.03 +- 0.01","4.03"),
(1077,"Sec 5.3","AzV 214 best-fit vs photometric R(V) deviation","56%","which is 56% higher than the photometric value","56"),
(1078,"Sec 5.3","SMC 5-398 reduced chi2 at photometric R(V); this work","0.26","SMC 5-398 has a reduced chi2 of 0.26 at the photometric R(V)","0.26"),
(1080,"Sec 5.3","MR12 Star 9 unbinned best-fit R(V) hits bound","8","the R(V) value always hits the fit bound of 8","8"),
(1082,"Sec 5.3","MR12 Star 9 bin size","10 A","When binned to a resolution of 10 A","10"),
(1082,"Sec 5.3","MR12 Star 9 best-fit R(V); binned; this work","2.82 +- 0.04","we get a best-fit R(V) of 2.82 +- 0.04","2.82"),
(1082,"Sec 5.3","[external] MR12 Star 9 photometric R(V) (G24)","2.92 +- 1.9","consistent with the photometric value of 2.92 +- 1.9","2.92"),
(1082,"Sec 5.3","MR12 Star 9 reduced chi2; binned (at best-fit or photometric unstated)","0.55","with a reduced chi2 of 0.55","0.55"),
# Sec 5.4
(1113,"Fig 6 caption","Residual percentile band","16th--84th percentile","the shaded region ... represents the 16th--84th percentile range","16th"),
(1113,"Fig 6 caption","x bin width for residual medians","0.15 micron^-1","across the sightlines in bins of 0.15","0.15"),
(1120,"Sec 5.4","LMC median residual range (data - model at photometric R(V))","-0.11 to 0.17","For the LMC the median residual lies between -0.11 and 0.17","-0.11"),
(1120,"Sec 5.4","SMC median residual range for x <~ 7.5","-0.03 to 0.17","for the SMC it lies between -0.03 and 0.17 for x <~ 7.5","-0.03"),
(1120,"Sec 5.4","SMC median residual maximum above x ~ 7.5","0.31","and reaches 0.31 above it","0.31"),
(1123,"Sec 5.4","LMC2 sightlines with fitted R(V) below photometric","7 of 8","7 of 8 sightlines recover values that are lower than the photometric value","7 of 8"),
(1125,"Sec 5.4","R(V) needed by CCM-method LMC2 curve to match average","about 3","requires a higher average R(V) value of about 3","3"),
(1127,"Sec 5.4","LMC2 offset: CCM-fit R(V) vs nominal; and median negative offset of recovered R(V)","around 8%","deviation ... is around 8% which is also the median negative offset","8"),
# Sec 5.5
(1137,"Sec 5.5","Delta_R range across families; optical-NIR-only fit","6%--8%","Fitting the optical-NIR extinction alone recovers R(V) across all sightlines with Delta_R between 6%--8%","6"),
(1138,"Sec 5.5","LMC sightlines within 10% of photometric R(V); optical-NIR fit","8 of 9","8 of 9 against 6 of 9 for the LMC","8 of 9"),
(1138,"Sec 5.5","LMC sightlines within 10% of photometric R(V); UV-only fit","6 of 9","8 of 9 against 6 of 9 for the LMC","6 of 9"),
(1138,"Sec 5.5","LMC2 sightlines within 10%; optical-NIR fit","6 of 8","6 of 8 against 4 of 8 for the LMC2","6 of 8"),
(1138,"Sec 5.5","LMC2 sightlines within 10%; UV-only fit","4 of 8","6 of 8 against 4 of 8 for the LMC2","4 of 8"),
(1139,"Sec 5.5","SMC sightlines within 10%; UV-only fit","11 of 16","the UV fit does sightly better with 11 of 16 sightlines recovering R(V) within 10%","11 of 16"),
(1139,"Sec 5.5","SMC sightlines within 10%; optical-NIR fit","10 of 16","against 10 of 16 with just the optical-NIR segment","10 of 16"),
(1151,"Sec 5.5","SMC Delta_R; UV-only fit (in-sample)","4.6%","The Delta_R is 4.6% an improvement from the 8% recovered using optical-NIR","4.6"),
(1151,"Sec 5.5","SMC Delta_R; optical-NIR fit","8%","an improvement from the 8% recovered using optical-NIR extinction","8"),
(1153,"Sec 5.5","LMC Delta_R; UV-only fit","6%","Delta_R using only the UV extinction is 6%","6"),
(1153,"Sec 5.5","LMC Delta_R; optical-NIR fit","7%","close to the 7% Delta_R using optical-NIR fit alone","7"),
(1154,"Sec 5.5","LMC2 Delta_R; optical-NIR fit","6%","with a Delta_R of 6% compared to 10% with the UV curve","6"),
(1154,"Sec 5.5","LMC2 Delta_R; UV-only fit","10%","compared to 10% with the UV curve","10"),
(1169,"Fig 7 caption","x range of optical-NIR-only R(V) fit","0.455 <= x <= 3.3 micron^-1","fitting just the optical and NIR sections (0.455 <= x <= 3.3)","0.455"),
(1169,"Fig 7 caption","x range of UV-only R(V) fit","3.3 < x < 8 micron^-1","fitting the UV segment only (3.3 < x < 8)","3.3<x<8"),
(1169,"Fig 7 caption","Shaded band half-width around photometric R(V)","10%","The shaded region represents the region within 10% of the photometric R(V)","10"),
(1169,"Fig 7 caption","Number of SMC sightlines with J used in optical fit","5","the optical fits use U; B and V and J for five sightlines","five"),
# Sec 5.6
(1176,"Sec 5.6","SMC sightlines described by functional form","14 of 16","where 14 of the 16 curves are described by the functional form","14"),
(1177,"Sec 5.6","SMC sightlines used / G24 total","16 of 32","the 16 sightlines used here are a subset of 32 sightlines","32"),
(1188,"Sec 5.6","[external] Typical photometric R(V) uncertainty","10--30%","they have associated uncertainties of 10--30%","10--30"),
(1206,"Sec 5.6","SMC 84th-16th percentile scatter width at x=4","0.20","width at x=4 is 0.20 for the SMC","0.20"),
(1206,"Sec 5.6","LMC 84th-16th percentile scatter width at x=4","0.22","0.22 for the LMC","0.22"),
(1206,"Sec 5.6","LMC2 84th-16th percentile scatter width at x=4","0.36","0.36 for the LMC2","0.36"),
(1206,"Sec 5.6","SMC 84th-16th percentile scatter width at x=8","0.72","increases to 0.72 for the SMC","0.72"),
(1206,"Sec 5.6","LMC 84th-16th percentile scatter width at x=8","1.14","1.14 for the LMC","1.14"),
(1206,"Sec 5.6","LMC2 84th-16th percentile scatter width at x=8","0.84","0.84 for the LMC2 at x=8","0.84"),
# Sec 6
(1334,"Sec 6.2","AzV 456 best-fit R(V); LMC2 (this work)","2.37","LMC2 extinction curve returns an R(V) value of 2.37","2.37"),
(1334,"Sec 6.2","[external] AzV 456 photometric R(V) (G24)","2.39","closest to the photometric value of 2.39","2.39"),
(1334,"Sec 6.2","AzV 456 reduced chi2; LMC2 (this work)","1.6","has the lowest reduced chi2 of 1.6","1.6"),
(1334,"Sec 6.2","x of LMC2 residual deviation for AzV 456","x ~ 5.4 micron^-1","scatter around zero with a slight deviation at x ~ 5.4","5.4"),
(1339,"Fig 8 caption","AzV 456 bin size","10 A","binned to a resolution of 10 A","10"),
(1339,"Fig 8 caption","AzV 456 reduced chi2; LMC2","1.6","with a reduced chi2 of 1.6","1.6"),
(1339,"Fig 8 caption","[external] AzV 456 photometric R(V)","2.39","consistent with the photometric R(V) of 2.39","2.39"),
(1339,"Fig 8 caption","x of LMC2 residual deviation","x ~ 5.4 micron^-1","slight deviation at x ~ 5.4","5.4"),
]
T3 = [
(1366,"Table 3 (row LMC2 (this work); col Best-fit R(V))","AzV 456 best-fit R(V); LMC2 this work","2.37"),
(1366,"Table 3 (row LMC2 (this work); col Reduced chi2)","AzV 456 reduced chi2; LMC2 this work","1.6"),
(1367,"Table 3 (row LMC (this work); col Best-fit R(V))","AzV 456 best-fit R(V); LMC this work","2.66"),
(1367,"Table 3 (row LMC (this work); col Reduced chi2)","AzV 456 reduced chi2; LMC this work","4.0"),
(1368,"Table 3 (row Milky Way (CCM); col Best-fit R(V))","AzV 456 best-fit R(V); CCM89 Milky Way","2.54"),
(1368,"Table 3 (row Milky Way (CCM); col Reduced chi2)","AzV 456 reduced chi2; CCM89 Milky Way","7.4"),
(1369,"Table 3 (row SMC (this work); col Best-fit R(V))","AzV 456 best-fit R(V); SMC this work","2.85"),
(1369,"Table 3 (row SMC (this work); col Reduced chi2)","AzV 456 reduced chi2; SMC this work","14.9"),
]
P3 = [
(1383,"Sec 6.3.1","Recommended validity range in x","0.455 <= x <= 8 micron^-1","limited to the wavelength range 0.455 <= x <= 8","0.455"),
(1387,"Sec 6.3.2","SMC curve uncertainty (sightline scatter) at x=4","0.10","has an uncertainty of 0.10 at x = 4 ... (see Table 4)","0.10"),
(1387,"Sec 6.3.2","SMC curve uncertainty (sightline scatter) at x=8","0.36","which then increases to 0.36 at x = 8","0.36"),
(1390,"Sec 6.3.2","SMC Delta_R leave-one-out (recommended R(V) systematic)","4.6%","4.6% for the SMC; 5.3% for the LMC; and 10.1% for the LMC2","4.6"),
(1390,"Sec 6.3.2","LMC Delta_R leave-one-out","5.3%","5.3% for the LMC","5.3"),
(1390,"Sec 6.3.2","LMC2 Delta_R leave-one-out","10.1%","10.1% for the LMC2","10.1"),
(1393,"Sec 6.3.2","Difference at x=8 between alt. automated SMC coefficients and adopted; R(V)=2","about 6%","differ from our curve at x = 8 by about 6% at R(V) = 2","6"),
(1393,"Sec 6.3.2","Difference at x=8 between alt. automated SMC coefficients and adopted; R(V)=5.6","up to 12.5%","and up to 12.5% at R(V) = 5.6","12.5"),
(1393,"Sec 6.3.2","SMC data R(V) range (stated as upper and lower)","2 and 5.6","where 2 and 5.6 are the upper and lower R(V) values within which we have SMC data","5.6"),
(1394,"Sec 6.3.2","Recommended SMC far-UV uncertainty away from R(V)~3","about 10%","Thus an uncertainty of about 10% should be allowed there","10"),
]
T4 = [
(1424,"Table 4 (row Calibration; col SMC)","Number of SMC calibration sightlines","16"),
(1424,"Table 4 (row Calibration; col LMC)","Number of LMC calibration sightlines","9"),
(1424,"Table 4 (row Calibration; col LMC2)","Number of LMC2 calibration sightlines","8"),
(1425,"Table 4 (row Photometric R(V); col SMC)","Photometric R(V) of SMC average","3.02"),
(1425,"Table 4 (row Photometric R(V); col LMC)","Photometric R(V) of LMC average","3.41"),
(1425,"Table 4 (row Photometric R(V); col LMC2)","Photometric R(V) of LMC2 average","2.76"),
(1426,"Table 4 (row R(V) range; col SMC)","SMC calibrated R(V) range","2.0--5.6"),
(1426,"Table 4 (row R(V) range; col LMC)","LMC calibrated R(V) range","3.15--3.96"),
(1426,"Table 4 (row R(V) range; col LMC2)","LMC2 calibrated R(V) range","1.68--3.41"),
(1427,"Table 4 (row Validity in x; all)","Validity range in x using data","0.455--8 micron^-1"),
(1427,"Table 4 (row Validity in x; all)","Untested CCM-only range in x","0.3--0.455 micron^-1"),
(1429,"Table 4 (row Scatter x=4; col SMC)","SMC sightline scatter at x=4 (statistic unstated)","0.12"),
(1429,"Table 4 (row Scatter x=4; col LMC)","LMC sightline scatter at x=4","0.11"),
(1429,"Table 4 (row Scatter x=4; col LMC2)","LMC2 sightline scatter at x=4","0.18"),
(1430,"Table 4 (row Scatter x=8; col SMC)","SMC sightline scatter at x=8 (statistic unstated)","0.28"),
(1430,"Table 4 (row Scatter x=8; col LMC)","LMC sightline scatter at x=8","0.57"),
(1430,"Table 4 (row Scatter x=8; col LMC2)","LMC2 sightline scatter at x=8","0.42"),
(1431,"Table 4 (row Far UV x=8 R(V) near limits; col SMC)","SMC far-UV uncertainty near R(V) limits","+-10%"),
(1432,"Table 4 (row Known problems; col LMC2)","LMC2 fitted R(V) bias","~8% low"),
]
P4 = [
(1444,"Sec 7","Validity range short end","1250 A (x = 8 micron^-1)","reliable between about 1250 A (x = 8) and the K band (2.2 micron)","1250"),
(1444,"Sec 7","Validity range long end","2.2 micron (K band)","and the K band (2.2 micron)","2.2"),
(1453,"Sec 7 item 1","Max |best-fit - nominal| R(V) for averages","within 0.12","at an R(V) within 0.12 of the value quoted for that average","0.12"),
(1453,"Sec 7 item 1","SMC best-fit R(V) to average","3.03","For the SMC the best-fitting value 3.03","3.03"),
(1453,"Sec 7 item 1","[external] SMC average R(V) (G24)","3.02 +- 0.18","agrees closely with the 3.02 +- 0.18 of Gordon24","0.18"),
(1453,"Sec 7 item 1","LMC2 best-fit R(V) to average","2.75","for the LMC2 the best-fitting 2.75 matches the nominal 2.76","2.75"),
(1453,"Sec 7 item 1","[external] LMC2 nominal R(V) (G03)","2.76","matches the nominal 2.76 of Gordon03","2.76"),
(1453,"Sec 7 item 1","LMC best-fit R(V) to average","3.29","For the LMC it is 3.29 against a nominal 3.41","3.29"),
(1453,"Sec 7 item 1","[external] LMC nominal R(V) (G03)","3.41","against a nominal 3.41","3.41"),
(1457,"Sec 7 item 2","Number of SMC sightlines evaluated","16","at the photometric R(V) of each of the 16 sightlines with no free parameters","16"),
(1457,"Sec 7 item 2","SMC median reduced chi2 at photometric R(V); UV only (x>3.3); this work; Star 9 binned","0.72","reproduces their UV extinction (x > 3.3) with a median reduced chi2 of 0.72","0.72"),
(1457,"Sec 7 item 2","SMC sightlines with reduced chi2 < 2; this work; Star 9 binned","13 of 16","with 13 of the 16 below 2 (with the MR12 Star 9 sightline binned)","13 of"),
(1457,"Sec 7 item 2","SMC median reduced chi2 at photometric R(V); CCM89 Milky Way","4.1","The Milky Way relation of CCM gives a reduced chi2 of 4.1 on the same data","4.1"),
(1466,"Sec 7 item 3","LMC2 fitted R(V) bias vs G03 photometric","about 8 per cent below","fitted LMC2 R(V) values are systematically about 8 per cent below","8 per"),
(1471,"Sec 7 item 5","Growth factor of sightline scatter between x=4 and x=8","two to five","grows by a factor of two to five between x = 4 and 8","two to five"),
(1471,"Sec 7 item 5","Number of sightlines setting high-R(V) end of SMC calibration","1 (a single sightline)","the high-R(V) end of the SMC calibration rests on a single sightline","single"),
(1474,"Sec 7 item 6","Sightlines needed to constrain LMC R(V) dependence as well as SMC","about 170","would require about 170 sightlines given the available range of R(V) (see Appendix A)","170"),
# Appendix A
(1650,"App A","LMC trade-off weight kappa (cross-validated)","0.003","For the LMC the value of kappa thus obtained is 0.003","0.003"),
(1650,"App A","LMC Delta_R out-of-sample; trade-off","5.5%","the reduced chi2 is the same and the out-of-sample deviation is 5.5%","5.5"),
(1651,"App A","LMC2 trade-off weight kappa","1","For the LMC2 the value of kappa is 1","kappa$ is 1"),
(1651,"App A","LMC2 Delta_R out-of-sample; trade-off","8.2%","the out-of-sample deviation improves to 8.2%","8.2"),
(1651,"App A","LMC2 reduced chi2 to average; manual (before trade-off)","0.090","with the reduced chi2 rising from 0.090 to 0.143","0.090"),
(1651,"App A","LMC2 reduced chi2 to average; trade-off","0.143","rising from 0.090 to 0.143 and b2 at its lower bound","0.143"),
(1653,"App A","Number of SMC kappa values (stated two ways)","six values / eight steps","kappa was fixed at six values spanning a range of 0 to 10 in eight logarithmically spaced steps","six"),
(1653,"App A","SMC kappa range","0 to 10","spanning a range of 0 to 10","0 to 10"),
(1655,"App A","SMC reduced chi2 to average; trade-off alternative coefficients","1.97--2.06","coefficients do exist that fit the average better than ours with a reduced chi2 of 1.97--2.06","1.97"),
(1655,"App A","SMC reduced chi2 to average; adopted coefficients","3.07","against 3.07","3.07"),
(1655,"App A","SMC Delta_R out-of-sample; trade-off alternative coefficients","4.5--4.9%","their out-of-sample deviation ranges between 4.5--4.9%","4.5"),
# Appendix B
(1669,"Fig A2 caption (fig:lmc2_slines)","[external] Sk -69 256 R(V) (G03)","0.64","because of its unphysically low R(V) of 0.64","0.64"),
(1676,"Fig A3 caption (fig:smc_slines)","SMC sightlines shown / total","15 of 16","15 of the 16 sightlines from the SMC steep subset","15 of"),
]

rows = []
def add(line, loc, q, v, ctx, tok=None):
    if tok is not None and tok not in ln(line):
        print("CHECK FAIL", line, tok, file=sys.stderr)
    rows.append([line, loc, q, v, ctx.replace(",", ";")])

for r in P: add(*r)

# Table 1 parse
cols = ["a1","a2","a3","fa1","fa2","b1","b2","b3","fb1","fb2","gamma"]
for n in (1026,1027,1028):
    cells = [c.strip().rstrip("\\").strip() for c in ln(n).split("&")]
    fam = cells[0]
    for c, v in zip(cols, cells[1:]):
        v = v.replace("\\\\","").strip()
        rows.append([n, f"Table 1 (row {fam}; col {c})", f"{fam} UV coefficient {c} (adopted)", v, f"Table 1 tab:pars {fam} {c}"])
# Table 2 parse
cols2 = ["Nominal R(V)","Best-fit R(V)","chi2_all","chi2_UV","x_chi2","chi2_x fraction","chi2_x removed"]
qd = {"Nominal R(V)":"[external] nominal/photometric R(V) of average with uncertainty",
      "Best-fit R(V)":"best-fit R(V) to average (all x)",
      "chi2_all":"reduced chi2 to average; all x; at photometric R(V)",
      "chi2_UV":"reduced chi2 to average; UV only; at photometric R(V)",
      "x_chi2":"x (micron^-1) of single point dominating chi2",
      "chi2_x fraction":"fraction of chi2 from dominant point",
      "chi2_x removed":"reduced chi2 to average with dominant point removed"}
for n in (1045,1046,1047):
    cells = [c.strip() for c in ln(n).replace("\\\\","").split("&")]
    fam = cells[0]
    for c, v in zip(cols2, cells[1:]):
        v = v.replace("$\\pm$","+-").strip()
        rows.append([n, f"Table 2 (row {fam}; col {c})", f"{fam} {qd[c]}", v, f"Table 2 tab:avg {fam} {c}"])

for r in P2: add(*r)
for (n,loc,q,v) in T3:
    if v not in ln(n): print("T3 FAIL", n, v, file=sys.stderr)
    rows.append([n,loc,q,v,"Table 3 tab:example_fit AzV 456"])
for r in P3: add(*r)
for (n,loc,q,v) in T4:
    rows.append([n,loc,q,v,"Table 4 tab:usage"])
for r in P4: add(*r)

# Table 5 parse
cols5 = ["Photometric R(V)","R(V)_UV","DeltaR(V)_UV %","R(V)_opt","DeltaR(V)_opt %","CCM R(V)_UV","chi2_fixed","chi2_fit","RMS_fixed","RMS_fit"]
q5 = {"Photometric R(V)":"[external] photometric R(V) (G24/G03)",
      "R(V)_UV":"best-fit R(V); UV-only fit; this work (stat. error)",
      "DeltaR(V)_UV %":"percent deviation of UV-only R(V) from photometric",
      "R(V)_opt":"best-fit R(V); optical-NIR-only fit",
      "DeltaR(V)_opt %":"percent deviation of optical-NIR R(V) from photometric",
      "CCM R(V)_UV":"best-fit R(V); UV-only; CCM89 Milky Way null",
      "chi2_fixed":"reduced chi2 at photometric R(V); this work (no free params)",
      "chi2_fit":"reduced chi2 at best-fit R(V); this work",
      "RMS_fixed":"RMS residual at photometric R(V); this work",
      "RMS_fit":"RMS residual at best-fit R(V); this work"}
for n in range(1563,1596):
    cells = [c.strip() for c in ln(n).replace("\\\\","").split("&")]
    fam = cells[0]; sl = re.sub(r"\\tnote\{1\}","",cells[1]).replace("~"," ").replace("$-$","-")
    for c, v in zip(cols5, cells[2:]):
        if v == "\\ldots": continue
        v = v.replace("$\\pm$","+-").strip()
        rows.append([n, f"Table 5 (row {fam} {sl}; col {c})", f"{fam} {sl} {q5[c]}", v, f"Table 5 tab:sightlines {fam} {sl}"])

rows.sort(key=lambda r: r[0])  # stable: preserves within-line order
with open(OUT,"w",newline="") as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL)
    w.writerow(["id","line","location","quantity","value","context"])
    for i,r in enumerate(rows,1):
        w.writerow([f"N{i:03d}"]+r)
print(len(rows))
