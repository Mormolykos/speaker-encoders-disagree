# Experiment A — final statistical analysis

```
====================================================================================================
EXPERIMENT A — FINAL ANALYSIS. 12 encoders, identical frozen trials.
Paired bootstrap on the DIFFERENCE; speakers resampled, never trials.
====================================================================================================

1. POOLED OVER THE FIVE EXPRESSIVE CONDITIONS (neutral excluded)
encoder                 params  corpus           EER  95% CI
--------------------------------------------------------------------------
ecapa                    20.80  VoxCeleb2      0.146  [0.092, 0.177]
campplus                  6.85  unknown (shi   0.233  [0.171, 0.277]
redimnet_b2               5.07  VoxCeleb2      0.133  [0.073, 0.176]
redimnet_b3               3.23  VoxCeleb2      0.097  [0.047, 0.139]
redimnet_b5               7.66  VoxCeleb2      0.086  [0.041, 0.119]
redimnet_b6              15.02  VoxCeleb2      0.067  [0.033, 0.094]
redimnet_b6_lm           15.02  VoxCeleb2      0.064  [0.034, 0.082]
redimnet2_b6             12.39  VoxCeleb2      0.089  [0.043, 0.124]
redimnet_b3_ptn           3.23  VoxCeleb2      0.109  [0.054, 0.154]
redimnet_b5_ptn           7.66  VoxCeleb2      0.097  [0.050, 0.130]
redimnet_M_vb2            4.81  VoxBlink2+     0.058  [0.030, 0.086]
redimnet_M_vb2_ptn        4.81  VoxBlink2      0.047  [0.024, 0.072]
redimnet_S_vb2            3.15  VoxBlink2+     0.079  [0.042, 0.107]
redimnet_S_vb2_ptn        3.15  VoxBlink2      0.072  [0.036, 0.099]

Lowest point estimate: redimnet_M_vb2_ptn (0.047). Every comparison below is
PAIRED against it, which is the correct test for identical trials.

2. PAIRED COMPARISONS AGAINST REDIMNET_M_VB2_PTN
encoder                   dEER  95% CI of difference    verdict
----------------------------------------------------------------------------------------------------
redimnet_M_vb2          +0.011  [+0.001, +0.020]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_M_vb2
redimnet_b6_lm          +0.017  [+0.001, +0.029]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_b6_lm
redimnet_b6             +0.020  [+0.004, +0.033]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_b6
redimnet_S_vb2_ptn      +0.025  [+0.006, +0.036]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_S_vb2_ptn
redimnet_S_vb2          +0.031  [+0.014, +0.046]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_S_vb2
redimnet_b5             +0.038  [+0.007, +0.068]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_b5
redimnet2_b6            +0.042  [+0.010, +0.070]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet2_b6
redimnet_b3             +0.049  [+0.020, +0.083]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_b3
redimnet_b5_ptn         +0.050  [+0.018, +0.072]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_b5_ptn
redimnet_b3_ptn         +0.062  [+0.024, +0.094]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_b3_ptn
redimnet_b2             +0.086  [+0.041, +0.116]      ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_b2
ecapa                   +0.098  [+0.062, +0.120]      ESTABLISHED: redimnet_M_vb2_ptn lower than ecapa
campplus                +0.185  [+0.136, +0.230]      ESTABLISHED: redimnet_M_vb2_ptn lower than campplus

3. MATCHED-SIZE COMPARISONS — corpus with parameter count held ~constant
----------------------------------------------------------------------------------------------------
REGIME-MATCHED 3.15M vb2/ptn vs 3.23M vox2/ptn  -0.037  [-0.065, -0.013]   ESTABLISHED: redimnet_S_vb2_ptn lower than redimnet_b3_ptn
REGIME-MATCHED 4.81M vb2/ptn vs 5.07M vox2/ptn  -0.086  [-0.115, -0.041]   ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_b2
3.15M VoxBlink2 vs 3.23M VoxCeleb2/ft       -0.024  [-0.053, -0.005]   ESTABLISHED: redimnet_S_vb2_ptn lower than redimnet_b3
3.15M VoxBlink2+ vs 3.23M VoxCeleb2/ft      -0.018  [-0.048, +0.002]   suggestive only (redimnet_S_vb2 lower), interval includes 0
4.81M VoxBlink2+ vs 5.07M VoxCeleb2/ptn     -0.075  [-0.104, -0.037]   ESTABLISHED: redimnet_M_vb2 lower than redimnet_b2
cross-size check 3.15M vb2/ptn vs 7.66M vox2/ptn  -0.025  [-0.040, -0.006]   ESTABLISHED: redimnet_S_vb2_ptn lower than redimnet_b5_ptn

4. PRETRAIN-ONLY vs FINE-TUNED — same architecture, same size, both corpora
   negative = pretrain-only has the LOWER error
----------------------------------------------------------------------------------------------------
VoxBlink2  M : ptn vs ft_mix                -0.011  [-0.020, -0.001]   ESTABLISHED: redimnet_M_vb2_ptn lower than redimnet_M_vb2
VoxBlink2  S : ptn vs ft_mix                -0.006  [-0.016, +0.002]   suggestive only (redimnet_S_vb2_ptn lower), interval includes 0
VoxCeleb2  b3: ptn vs ft_lm                 +0.012  [-0.000, +0.026]   suggestive only (redimnet_b3 lower), interval includes 0
VoxCeleb2  b5: ptn vs ft_lm                 +0.012  [-0.012, +0.025]   suggestive only (redimnet_b5 lower), interval includes 0
VoxCeleb2  b6: ptn vs ft_lm                 +0.003  [-0.010, +0.016]   suggestive only (redimnet_b6_lm lower), interval includes 0

  VoxBlink2: pretrain-only lower in 2/2 pairs, 1 established
  VoxCeleb2: pretrain-only lower in 0/3 pairs, 0 established
  If the direction differs by corpus, the effect is corpus-specific and
  no general claim about fine-tuning is supported.

5. CAMPPLUS — the encoder Chatterbox conditions on
----------------------------------------------------------------------------------------------------
campplus vs redimnet_M_vb2_ptn      +0.185  [+0.136, +0.230]   ESTABLISHED: redimnet_M_vb2_ptn lower than campplus
campplus vs redimnet_M_vb2          +0.174  [+0.126, +0.222]   ESTABLISHED: redimnet_M_vb2 lower than campplus
campplus vs redimnet_b6_lm          +0.168  [+0.125, +0.207]   ESTABLISHED: redimnet_b6_lm lower than campplus
campplus vs redimnet_b6             +0.165  [+0.120, +0.210]   ESTABLISHED: redimnet_b6 lower than campplus
campplus vs redimnet_S_vb2_ptn      +0.160  [+0.120, +0.205]   ESTABLISHED: redimnet_S_vb2_ptn lower than campplus
campplus vs redimnet_S_vb2          +0.154  [+0.116, +0.194]   ESTABLISHED: redimnet_S_vb2 lower than campplus
campplus vs redimnet_b5             +0.147  [+0.104, +0.190]   ESTABLISHED: redimnet_b5 lower than campplus
campplus vs redimnet2_b6            +0.143  [+0.098, +0.190]   ESTABLISHED: redimnet2_b6 lower than campplus
campplus vs redimnet_b3             +0.136  [+0.086, +0.183]   ESTABLISHED: redimnet_b3 lower than campplus
campplus vs redimnet_b5_ptn         +0.135  [+0.097, +0.181]   ESTABLISHED: redimnet_b5_ptn lower than campplus
campplus vs redimnet_b3_ptn         +0.123  [+0.076, +0.175]   ESTABLISHED: redimnet_b3_ptn lower than campplus
campplus vs redimnet_b2             +0.099  [+0.054, +0.157]   ESTABLISHED: redimnet_b2 lower than campplus
campplus vs ecapa                   +0.087  [+0.058, +0.131]   ESTABLISHED: ecapa lower than campplus

6. CONDITION BY CONDITION — is the ordering stable?
encoder                NeutralHe     Happy     Angry    Scared   Whisper  Shouting
----------------------------------------------------------------------------------
redimnet_M_vb2_ptn         0.000     0.031     0.027     0.050     0.038     0.062
redimnet_M_vb2             0.000     0.043     0.038     0.066     0.031     0.075
redimnet_b6_lm             0.000     0.035     0.047     0.075     0.069     0.069
redimnet_b6                0.000     0.069     0.044     0.078     0.047     0.074
redimnet_S_vb2_ptn         0.000     0.047     0.047     0.074     0.060     0.094
redimnet_S_vb2             0.000     0.060     0.060     0.075     0.065     0.106
redimnet_b5                0.000     0.078     0.075     0.091     0.069     0.112
redimnet2_b6               0.000     0.056     0.072     0.096     0.078     0.112
redimnet_b3                0.000     0.094     0.050     0.100     0.107     0.100
redimnet_b5_ptn            0.000     0.087     0.085     0.098     0.069     0.121
redimnet_b3_ptn            0.000     0.103     0.069     0.103     0.090     0.122
redimnet_b2                0.000     0.112     0.085     0.112     0.091     0.156
ecapa                      0.003     0.112     0.107     0.103     0.112     0.165
campplus                   0.031     0.129     0.163     0.228     0.228     0.256

lowest per condition: Happy=redimnet_M_vb2_ptn, Angry=redimnet_M_vb2_ptn, Scared=redimnet_M_vb2_ptn, Whisper=redimnet_M_vb2, Shouting=redimnet_M_vb2_ptn

7. PER SPEAKER — does the leader hold for every individual?
speaker       redimnet_M_vb2_ptn      redimnet_b6_lm               ecapa            campplus
--------------------------------------------------------------------------------------------
Chrisa                     0.004               0.019               0.035               0.075
Elena                      0.096               0.106               0.190               0.250
Fotis                      0.035               0.046               0.140               0.185
Gianna                     0.006               0.006               0.085               0.290
Giouli                     0.004               0.006               0.046               0.096
Irini                      0.040               0.065               0.110               0.300
Pan                        0.035               0.071               0.154               0.325
Synovia                    0.050               0.065               0.185               0.235

lowest EER per speaker, across all 12: redimnet_M_vb2_ptnx3, redimnet_M_vb2x2, redimnet_b6x2, redimnet_S_vb2_ptnx1
(redimnet_M_vb2_ptn is lowest for 3 of 8 speakers)
```
