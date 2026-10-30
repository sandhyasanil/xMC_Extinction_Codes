# C8: draft email to Karl Gordon (for Vikram to send; the agent has not sent anything)

**To:** Karl Gordon (STScI)
**Subject:** Gordon et al. 2003 LMC/LMC2 curves and Table 4 uncertainties; a question on the G24 SMC files

Dear Karl,

Sandhya Sanil Kumar and I are finishing a paper that gives R(V)-dependent analytic forms (CCM-style) for the SMC, LMC and
LMC2 extinction curves. It is calibrated on the individual sightlines of Gordon et al. (2003) and Gordon et al. (2024).
We have three questions, and would be grateful for any help.

1. **Individual G03 LMC and LMC2 curves.** We could not find the per-sightline E(λ−V)/E(B−V) curves of Gordon et al. (2003)
   in machine-readable form, so we digitised them from the figures. Would you be able to share the original curves?
   They would let us replace the digitised versions, which have a typical RMS of about 0.1 in A(λ)/A(V) against your FM90
   fits. They would also let us include Sk −69 206: our digitised curve for it is clearly wrong, so it is currently left
   out of the LMC sample.

2. **G03 Table 4 uncertainties.** In the arXiv version (astro-ph/0305257, Table A4), the uncertainty columns of the LMC
   Average and the LMC2 Supershell curves are identical to each other. In 24 of 25 rows they also equal the SMC Bar column
   shifted by two rows. Is this a typesetting error, and are the correct uncertainties available? We have not yet checked
   the published ApJ table. For the paper we currently weight these averages with uncertainties derived from the scatter
   of the individual sightlines.

3. **G24 SMC curves with NPTS = 0.** About 11 % of the points in each `*_ext_forecor_FM90.fits` curve from the Zenodo
   record (10.5281/zenodo.11187458) have NPTS = 0 and UNC = 0. We read these as positions with no valid measurement,
   and we have dropped them. Is that the intended reading?

Thank you very much.

Best regards,
Vikram Khaire
(with Sandhya Sanil Kumar)
