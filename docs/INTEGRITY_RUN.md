# Final statistical integrity pass — raw run

```
====================================================================================================
FINAL STATISTICAL INTEGRITY PASS
14 encoders, 8 speakers, expressive conditions only, B=20,000 draws, family-wise alpha=0.05
No new data. scores.csv and the frozen trial manifest are unchanged.
====================================================================================================

0. ESTIMATOR SELF-CHECK — weighted EER at unit weights vs spkproof
   max |weighted - reference| over 14 encoders: 0.00e+00
   PASS — the two schemes are identical at unit weights, as they must be.

   [4,000/20,000  4s]
   [8,000/20,000  8s]
   [12,000/20,000  12s]
   [16,000/20,000  16s]
   bootstrap done in 20s

====================================================================================================
ITEM 1 — THE RESAMPLING UNIT. Old scheme (resample ENROLL speakers)
versus corrected scheme (resample SPEAKERS, rebuild BOTH sides).
Identical draws, so the only difference is the scheme.
====================================================================================================
encoder                   EER  OLD 95% CI          CORRECTED 95% CI      width   width   ratio
                               (enroll only)       (speaker, dyadic)       old     new new/old
----------------------------------------------------------------------------------------------------
redimnet_M_vb2_ptn      0.047  [0.024, 0.071]       [0.017, 0.090]         0.046   0.073    1.58
redimnet_M_vb2          0.058  [0.031, 0.086]       [0.023, 0.101]         0.055   0.078    1.40
redimnet_b6_lm          0.064  [0.034, 0.081]       [0.032, 0.089]         0.047   0.057    1.21
redimnet_b6             0.067  [0.034, 0.094]       [0.028, 0.110]         0.060   0.082    1.37
redimnet_S_vb2_ptn      0.072  [0.037, 0.099]       [0.031, 0.113]         0.062   0.083    1.33
redimnet_S_vb2          0.079  [0.042, 0.106]       [0.038, 0.119]         0.064   0.081    1.26
redimnet_b5             0.086  [0.043, 0.119]       [0.046, 0.115]         0.076   0.069    0.92
redimnet2_b6            0.089  [0.044, 0.123]       [0.044, 0.124]         0.079   0.080    1.01
redimnet_b3             0.097  [0.048, 0.139]       [0.048, 0.133]         0.091   0.085    0.94
redimnet_b5_ptn         0.097  [0.051, 0.131]       [0.049, 0.139]         0.080   0.090    1.12
redimnet_b3_ptn         0.109  [0.055, 0.155]       [0.053, 0.153]         0.100   0.100    1.00
redimnet_b2             0.133  [0.074, 0.177]       [0.069, 0.181]         0.102   0.112    1.10
ecapa                   0.146  [0.094, 0.177]       [0.090, 0.178]         0.084   0.088    1.06
campplus                0.233  [0.172, 0.279]       [0.178, 0.280]         0.107   0.102    0.96

   marginal interval width ratio (corrected / old): median 1.11, min 0.92, max 1.58

   The claims rest on DIFFERENCES, not marginals. Same draws, both
   schemes, so any changed call below is the resampling unit alone:
vs the leader             dEER  OLD 95% CI          CORRECTED 95% CI    call change                 
----------------------------------------------------------------------------------------------------
redimnet_M_vb2          +0.011  [+0.001, +0.020]      [+0.001, +0.021]      unchanged                   
redimnet_b6_lm          +0.017  [+0.001, +0.029]      [-0.004, +0.033]      LOST (was established)      
redimnet_b6             +0.020  [+0.004, +0.033]      [-0.003, +0.037]      LOST (was established)      
redimnet_S_vb2_ptn      +0.025  [+0.006, +0.036]      [+0.007, +0.035]      unchanged                   
redimnet_S_vb2          +0.031  [+0.014, +0.046]      [+0.015, +0.049]      unchanged                   
redimnet_b5             +0.038  [+0.008, +0.068]      [+0.010, +0.065]      unchanged                   
redimnet2_b6            +0.042  [+0.010, +0.070]      [+0.013, +0.071]      unchanged                   
redimnet_b3             +0.049  [+0.020, +0.084]      [+0.019, +0.084]      unchanged                   
redimnet_b5_ptn         +0.050  [+0.019, +0.073]      [+0.020, +0.070]      unchanged                   
redimnet_b3_ptn         +0.062  [+0.025, +0.096]      [+0.027, +0.093]      unchanged                   
redimnet_b2             +0.086  [+0.043, +0.116]      [+0.040, +0.119]      unchanged                   
ecapa                   +0.098  [+0.061, +0.122]      [+0.059, +0.117]      unchanged                   
campplus                +0.185  [+0.138, +0.231]      [+0.150, +0.215]      unchanged                   

   paired-difference interval width ratio (corrected / old): median 0.98, min 0.70, max 1.36

====================================================================================================
ITEM 2 — MULTIPLE COMPARISONS. Families declared before testing.
====================================================================================================
  CONFIRMATORY (H1, PROTOCOL_A section 3: encoders differ materially
  under expressive phonation) = ALL 91 pairwise
  encoder comparisons. Reporting a subset of a pairwise family and
  correcting only that subset would understate the multiplicity, so the
  whole family is tested.
  EXPLORATORY E1 (corpus at matched size/regime) = 6 comparisons.
  EXPLORATORY E2 (pretrain-only vs fine-tuned)  = 5 comparisons.
  The 14 marginal intervals are descriptive and carry no claim.

CONFIRMATORY FAMILY: 29 of 91 pairwise comparisons survive
Holm-Bonferroni at family-wise alpha 0.05. Under the corrected
resampling scheme. Uncorrected, 59 would be called established.

====================================================================================================
ITEM 3 — WINNER'S CURSE. Observed leader: redimnet_M_vb2_ptn (0.047)
====================================================================================================
   How often is each encoder the argmin when the selection is REDONE
   inside every bootstrap draw? (this is the selection procedure's own
   sampling distribution, which is what a post-hoc winner needs)
      redimnet_M_vb2_ptn      89.4%
      redimnet_b6_lm           5.6%
      redimnet_b6              3.3%
      redimnet_M_vb2           1.6%
   The observed leader is selected in 89.4% of draws.

   Comparisons against redimnet_M_vb2_ptn, corrected resampling, Holm within the
   91-comparison confirmatory family:
encoder                   dEER  95% CI (uncorr.)              p  Holm@0.05   
----------------------------------------------------------------------------------------------------
redimnet_M_vb2          +0.011  [+0.001, +0.021]       0.0381  does not survive
redimnet_b6_lm          +0.017  [-0.004, +0.033]       0.1294  does not survive
redimnet_b6             +0.020  [-0.003, +0.037]       0.0833  does not survive
redimnet_S_vb2_ptn      +0.025  [+0.007, +0.035]       0.0022  does not survive
redimnet_S_vb2          +0.031  [+0.015, +0.049]       0.0001  SURVIVES    
redimnet_b5             +0.038  [+0.010, +0.065]       0.0086  does not survive
redimnet2_b6            +0.042  [+0.013, +0.071]       0.0017  does not survive
redimnet_b3             +0.049  [+0.019, +0.084]       0.0003  SURVIVES    
redimnet_b5_ptn         +0.050  [+0.020, +0.070]       0.0006  SURVIVES    
redimnet_b3_ptn         +0.062  [+0.027, +0.093]       0.0001  SURVIVES    
redimnet_b2             +0.086  [+0.040, +0.119]       0.0001  SURVIVES    
ecapa                   +0.098  [+0.059, +0.117]       0.0001  SURVIVES    
campplus                +0.185  [+0.150, +0.215]       0.0001  SURVIVES    

   NOT DISTINGUISHABLE from the observed leader after correction: 7 encoders
      redimnet_M_vb2_ptn, redimnet_M_vb2, redimnet_b6_lm, redimnet_b6, redimnet_S_vb2_ptn, redimnet_b5, redimnet2_b6

====================================================================================================
ITEM 5 — CAMPPLUS. Same family, same correction.
====================================================================================================
campplus vs redimnet_M_vb2_ptn      +0.185  [+0.150, +0.215]  p=0.0001  SURVIVES
campplus vs redimnet_M_vb2          +0.174  [+0.140, +0.207]  p=0.0001  SURVIVES
campplus vs redimnet_b6_lm          +0.168  [+0.134, +0.205]  p=0.0001  SURVIVES
campplus vs redimnet_b6             +0.165  [+0.130, +0.206]  p=0.0001  SURVIVES
campplus vs redimnet_S_vb2_ptn      +0.160  [+0.132, +0.195]  p=0.0001  SURVIVES
campplus vs redimnet_S_vb2          +0.154  [+0.126, +0.186]  p=0.0001  SURVIVES
campplus vs redimnet_b5             +0.147  [+0.104, +0.191]  p=0.0001  SURVIVES
campplus vs redimnet2_b6            +0.143  [+0.094, +0.192]  p=0.0002  SURVIVES
campplus vs redimnet_b3             +0.136  [+0.080, +0.183]  p=0.0002  SURVIVES
campplus vs redimnet_b5_ptn         +0.135  [+0.101, +0.178]  p=0.0001  SURVIVES
campplus vs redimnet_b3_ptn         +0.123  [+0.074, +0.172]  p=0.0002  SURVIVES
campplus vs redimnet_b2             +0.099  [+0.057, +0.154]  p=0.0004  SURVIVES
campplus vs ecapa                   +0.087  [+0.064, +0.127]  p=0.0001  SURVIVES
   13 of 13 CAMPPlus comparisons survive Holm correction.

====================================================================================================
ITEM 4 — CORPUS COMPARISONS. Exploratory family E1, corrected resampling,
Holm within E1. Architecture is FULLY confounded with corpus: every
VoxBlink2 checkpoint is M/S, every VoxCeleb2 one is b-series. No released
checkpoint crosses them, so none of these separates data from architecture.
====================================================================================================
----------------------------------------------------------------------------------------------------
REGIME-MATCHED 3.15M vb2/ptn vs 3.23M vox2/ptn -0.037  old [-0.066, -0.014]  corr [-0.067, -0.013]  Bonf [-0.085, -0.003]  p=0.0045  SURVIVES
REGIME-MATCHED 4.81M vb2/ptn vs 5.07M vox2/ptn -0.086  old [-0.116, -0.043]  corr [-0.119, -0.040]  Bonf [-0.135, -0.030]  p=0.0001  SURVIVES
3.15M vb2/ptn vs 3.23M vox2/ft                 -0.024  old [-0.053, -0.005]  corr [-0.060, -0.001]  Bonf [-0.078, +0.007]  p=0.0373  does not survive
3.15M vb2+ vs 3.23M vox2/ft                    -0.018  old [-0.048, +0.001]  corr [-0.053, +0.007]  Bonf [-0.070, +0.016]  p=0.2248  does not survive
4.81M vb2+ vs 5.07M vox2/ptn                   -0.075  old [-0.106, -0.038]  corr [-0.110, -0.035]  Bonf [-0.125, -0.025]  p=0.0001  SURVIVES
cross-size 3.15M vb2/ptn vs 7.66M vox2/ptn     -0.025  old [-0.041, -0.006]  corr [-0.043, -0.004]  Bonf [-0.052, +0.007]  p=0.0303  does not survive
   3 of 6 survive Holm at family-wise 0.05.

====================================================================================================
ITEM (fine-tuning) — Exploratory family E2. negative = pretrain-only lower.
====================================================================================================
----------------------------------------------------------------------------------------------------
VoxBlink2 M : ptn vs ft_mix                    -0.011  old [-0.020, -0.001]  corr [-0.021, -0.001]  Bonf [-0.025, +0.002]  p=0.0381  does not survive
VoxBlink2 S : ptn vs ft_mix                    -0.006  old [-0.016, +0.001]  corr [-0.019, +0.004]  Bonf [-0.022, +0.007]  p=0.1841  does not survive
VoxCeleb2 b3: ptn vs ft_lm                     +0.012  old [-0.001, +0.027]  corr [-0.007, +0.031]  Bonf [-0.013, +0.038]  p=0.2549  does not survive
VoxCeleb2 b5: ptn vs ft_lm                     +0.012  old [-0.011, +0.026]  corr [-0.016, +0.031]  Bonf [-0.023, +0.037]  p=0.5565  does not survive
VoxCeleb2 b6: ptn vs ft_lm                     +0.003  old [-0.010, +0.017]  corr [-0.016, +0.024]  Bonf [-0.022, +0.032]  p=0.7853  does not survive
   0 of 5 survive Holm at family-wise 0.05.

====================================================================================================
ITEM 6 — DOES PARAMETER COUNT ORDER THE PANEL? Descriptive only.
====================================================================================================
   Spearman rho(params, expressive EER) over 14 encoders = +0.135
   (a positive rho would mean MORE parameters go with HIGHER error; a
    strong negative rho would mean size predicts robustness)
      ecapa                  20.80 M   rank 13/14
      redimnet_b6            15.02 M   rank 4/14
      redimnet_b6_lm         15.02 M   rank 3/14
      redimnet2_b6           12.39 M   rank 8/14
      redimnet_S_vb2          3.15 M   rank 6/14
      redimnet_S_vb2_ptn      3.15 M   rank 5/14
      redimnet_b3             3.23 M   rank 9/14

====================================================================================================
SENSITIVITY — LEAVE ONE SPEAKER OUT (both sides), corrected scheme.
With 8 speakers, one individual could carry a pooled result.
====================================================================================================
dropped     leader                    its EER    E1 pair 1    E1 pair 2
----------------------------------------------------------------------------------------------------
Chrisa      redimnet_M_vb2_ptn          0.056       -0.034       -0.088
Elena       redimnet_M_vb2_ptn          0.035       -0.039       -0.087
Fotis       redimnet_M_vb2_ptn          0.049       -0.029       -0.069
Gianna      redimnet_M_vb2_ptn          0.050       -0.037       -0.076
Giouli      redimnet_M_vb2_ptn          0.053       -0.044       -0.099
Irini       redimnet_M_vb2_ptn          0.035       -0.038       -0.083
Pan         redimnet_M_vb2_ptn          0.054       -0.038       -0.091
Synovia     redimnet_M_vb2_ptn          0.048       -0.036       -0.075

   both E1 regime-matched deltas must stay negative for the corpus
   association to survive dropping any single speaker.

```
