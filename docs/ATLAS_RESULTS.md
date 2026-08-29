# Experiment B — vocal-state atlas

```
========================================================================================================
EXPERIMENT B — THE VOCAL-STATE ATLAS
8 speakers, same script, paired within speaker and within phrase.
B=20,000 speaker resamples, family-wise alpha=0.05. 0 duplicate phrase ids dropped.
========================================================================================================

B0 — THE NULL BAND. Split the NEUTRAL condition in half at random and
take the same delta between halves. This is what the corpus shows when
NOTHING changes. Any state effect below this is not a finding.

descriptor          null band (95th pct of |split-half delta|)
--------------------------------------------------------------------------------------------------------
f0_med                                                  0.2168
f0_iqr                                                  0.2220
f0_slope                                                1.1279
f0_perturb                                              0.0488
amp_perturb                                             0.0525
hnr                                                     0.0864
cpp                                                     0.1525
h1_h2                                                   0.2715
alpha_ratio                                             0.3406
hammarberg                                              0.6215
slope_0_500                                             0.0014
slope_500_1500                                          0.0005
voiced_frac                                             0.0144
voiced_run_med                                          0.0143
artic_rate                                              0.1580
hb_1k2k_2k5k                                            0.4975
hb_400_1k                                               0.3717

========================================================================================================
B1 — PAIRED STATE DELTAS. Per-speaker mean of (state clip - neutral clip), same phrase.
========================================================================================================
shared phrases per speaker and state (the paired sample size):
speaker        Angry     Happy    Scared  Shouting   Whisper
--------------------------------------------------------------------------------------------------------
Chrisa          1359      1359      1358      1359      1359
Elena           1360      1359      1359      1360      1360
Fotis           1359      1359      1359      1359      1359
Gianna          1358      1360      1360      1359      1360
Giouli          1359      1360      1360      1360      1359
Irini           1099      1100       502       500      1100
Pan             1360      1360      1360      1360      1360
Synovia         1360      1360      1360      1360      1360

FAMILY: 81 comparisons (17 descriptors x 5 states), Holm-Bonferroni at family-wise 0.05.
PRIMARY test = bootstrap over the 8 speakers (PROTOCOL_B amendment 3;
the pre-registered sign test could not fire at n=8 and was replaced).
A row is a FINDING only if all three hold: the bootstrap survives Holm,
the CI excludes zero, AND |effect| exceeds the B0 null band.
'x null' is the effect size: how many null bands the state moves it.
'signs' is descriptive — how many of the 8 speakers move the same way.

--- ANGRY -----------------------------------------------------------------------------------------------
descriptor         mean d   signs              95% CI   x null  dur-matched  verdict
f0_med             +4.885   8/8  [  +3.227,  +6.934]     22.5        4.805  FINDING
alpha_ratio        -6.023   0/8  [  -7.909,  -4.285]     17.7       -6.038  FINDING
hammarberg         -9.019   0/8  [ -11.967,  -5.922]     14.5       -9.402  FINDING
slope_500_1500     +0.005   7/8  [  +0.002,  +0.008]     10.0        0.005  FINDING
hb_400_1k          -3.459   0/8  [  -4.542,  -2.497]      9.3       -3.492  FINDING
slope_0_500        +0.012   7/8  [  +0.005,  +0.020]      8.8        0.014  FINDING
f0_perturb         +0.353   7/8  [  +0.068,  +0.835]      7.2        0.385  FINDING
hnr                +0.565   5/8  [  -0.166,  +1.323]      6.5        0.487  not established
cpp                -0.961   4/8  [  -2.707,  +0.442]      6.3       -0.971  not established
f0_iqr             +1.272   8/8  [  +0.631,  +2.029]      5.7        1.345  FINDING
amp_perturb        +0.222   7/8  [  +0.067,  +0.459]      4.2        0.240  FINDING
voiced_frac        -0.036   4/8  [  -0.158,  +0.072]      2.5       -0.035  not established
h1_h2              +0.362   5/8  [  -1.036,  +1.599]      1.3        0.252  not established
f0_slope           -0.733   3/8  [  -2.443,  +0.805]      0.7       -0.967  not established
hb_1k2k_2k5k       -0.290   3/8  [  -1.290,  +0.645]      0.6       -0.201  not established
artic_rate         -0.085   4/8  [  -0.750,  +0.548]      0.5        0.009  not established
voiced_run_med     -0.006   4/8  [  -0.050,  +0.038]      0.4       -0.007  not established

--- HAPPY -----------------------------------------------------------------------------------------------
descriptor         mean d   signs              95% CI   x null  dur-matched  verdict
f0_med             +6.534   8/8  [  +4.619,  +8.164]     30.1        6.541  FINDING
hnr                +2.121   8/8  [  +1.379,  +2.810]     24.5        2.075  FINDING
alpha_ratio        -5.924   0/8  [  -7.266,  -4.542]     17.4       -5.828  FINDING
hammarberg         -9.619   0/8  [ -10.980,  -8.256]     15.5       -9.680  FINDING
slope_0_500        +0.020   8/8  [  +0.015,  +0.026]     14.2        0.020  FINDING
slope_500_1500     +0.005   6/8  [  +0.002,  +0.008]      9.8        0.005  not established
f0_iqr             +2.155   8/8  [  +1.739,  +2.587]      9.7        2.140  FINDING
voiced_frac        +0.106   7/8  [  +0.031,  +0.205]      7.4        0.117  not established
h1_h2              +1.994   6/8  [  +0.438,  +3.856]      7.3        2.059  not established
hb_400_1k          -2.704   0/8  [  -3.710,  -1.738]      7.3       -2.621  FINDING
voiced_run_med     +0.096   8/8  [  +0.059,  +0.134]      6.7        0.085  FINDING
artic_rate         -0.667   0/8  [  -0.874,  -0.485]      4.2       -0.521  FINDING
f0_slope           -2.158   2/8  [  -3.935,  -0.473]      1.9       -2.191  not established
cpp                -0.284   3/8  [  -1.159,  +0.632]      1.9       -0.463  not established
f0_perturb         +0.030   6/8  [  -0.038,  +0.087]      0.6        0.021  not established
amp_perturb        -0.023   3/8  [  -0.082,  +0.036]      0.4        0.002  not established
hb_1k2k_2k5k       +0.204   3/8  [  -0.595,  +1.134]      0.4        0.314  not established

--- SCARED ----------------------------------------------------------------------------------------------
descriptor         mean d   signs              95% CI   x null  dur-matched  verdict
h1_h2              +8.558   8/8  [  +5.968, +11.071]     31.5        8.309  FINDING
hnr                +2.486   8/8  [  +1.517,  +3.638]     28.8        2.462  FINDING
f0_med             +5.850   8/8  [  +3.658,  +8.264]     27.0        6.127  FINDING
cpp                -2.038   1/8  [  -3.313,  -0.784]     13.4       -2.102  FINDING
alpha_ratio        -3.651   0/8  [  -4.640,  -2.695]     10.7       -3.992  FINDING
slope_500_1500     +0.004   8/8  [  +0.002,  +0.006]      8.3        0.004  FINDING
hammarberg         +2.548   5/8  [  -0.096,  +5.537]      4.1        1.604  not established
voiced_run_med     +0.058   7/8  [  +0.006,  +0.116]      4.0        0.050  not established
artic_rate         -0.597   1/8  [  -0.998,  -0.208]      3.8       -0.295  not established
hb_400_1k          -1.380   1/8  [  -2.078,  -0.579]      3.7       -1.378  FINDING
voiced_frac        +0.044   4/8  [  -0.037,  +0.157]      3.1        0.076  not established
slope_0_500        -0.004   2/8  [  -0.012,  +0.004]      2.8       -0.002  not established
amp_perturb        +0.131   6/8  [  -0.024,  +0.277]      2.5        0.223  not established
f0_iqr             -0.502   2/8  [  -1.194,  +0.146]      2.3       -0.549  not established
f0_slope           +1.316   6/8  [  +0.078,  +2.391]      1.2        0.762  not established
f0_perturb         -0.043   4/8  [  -0.204,  +0.093]      0.9       -0.014  not established
hb_1k2k_2k5k       -0.189   5/8  [  -1.265,  +0.799]      0.4       -0.064  not established

--- SHOUTING --------------------------------------------------------------------------------------------
descriptor         mean d   signs              95% CI   x null  dur-matched  verdict
f0_med            +11.278   8/8  [  +8.968, +13.439]     52.0       10.574  FINDING
hnr                +3.992   8/8  [  +3.061,  +5.129]     46.2        3.319  FINDING
alpha_ratio       -11.651   0/8  [ -14.114,  -9.189]     34.2      -11.854  FINDING
slope_500_1500     +0.011   8/8  [  +0.006,  +0.016]     23.4        0.010  FINDING
voiced_run_med     +0.302   8/8  [  +0.230,  +0.404]     21.1        0.194  FINDING
slope_0_500        +0.027   7/8  [  +0.015,  +0.037]     18.9        0.028  FINDING
hammarberg        -10.135   1/8  [ -13.748,  -5.971]     16.3      -11.542  FINDING
voiced_frac        +0.186   8/8  [  +0.113,  +0.273]     12.9        0.221  FINDING
artic_rate         -1.659   0/8  [  -2.083,  -1.324]     10.5       -0.775  FINDING
h1_h2              -2.131   3/8  [  -4.922,  +0.804]      7.8       -3.168  not established
amp_perturb        -0.364   0/8  [  -0.492,  -0.236]      6.9       -0.262  FINDING
hb_1k2k_2k5k       +2.384   5/8  [  -0.600,  +5.505]      4.8        1.812  not established
cpp                +0.522   5/8  [  -0.467,  +1.559]      3.4        0.181  not established
f0_perturb         -0.154   2/8  [  -0.314,  -0.022]      3.2       -0.134  not established
hb_400_1k          -0.990   3/8  [  -3.562,  +1.991]      2.7       -1.512  not established
f0_iqr             -0.075   4/8  [  -1.339,  +1.300]      0.3       -0.102  not established
f0_slope           +0.083   5/8  [  -2.316,  +2.399]      0.1       -1.093  not established

--- WHISPER ---------------------------------------------------------------------------------------------
descriptor         mean d   signs              95% CI   x null  dur-matched  verdict
slope_0_500        -0.069   0/8  [  -0.078,  -0.061]     49.1       -0.068  FINDING
cpp                -7.318   0/8  [  -8.059,  -6.546]     48.0       -7.379  FINDING
amp_perturb        +1.968   8/8  [  +1.585,  +2.303]     37.5        2.104  FINDING
voiced_frac        -0.425   0/8  [  -0.513,  -0.329]     29.5       -0.430  FINDING
hb_400_1k          -9.486   0/8  [ -10.990,  -7.793]     25.5       -9.934  FINDING
alpha_ratio        -6.850   0/8  [  -8.163,  -5.890]     20.1       -7.800  FINDING
slope_500_1500     +0.009   8/8  [  +0.007,  +0.012]     19.7        0.010  FINDING
hnr                -1.428   2/8  [  -2.133,  -0.621]     16.5       -1.316  FINDING
voiced_run_med     -0.146   0/8  [  -0.183,  -0.106]     10.2       -0.147  FINDING
h1_h2              -0.650   3/8  [  -2.524,  +1.170]      2.4       -1.190  not established
hb_1k2k_2k5k       -0.929   3/8  [  -2.755,  +0.540]      1.9       -1.189  not established
artic_rate         +0.284   6/8  [  -0.567,  +1.080]      1.8       -0.119  not established
hammarberg         +0.411   5/8  [  -3.572,  +3.462]      0.7       -1.046  not established
f0_med                         NOT MEASURABLE for whispered speech at any voicing threshold
f0_iqr                         NOT MEASURABLE for whispered speech at any voicing threshold
f0_slope                       NOT MEASURABLE for whispered speech at any voicing threshold
f0_perturb                     NOT MEASURABLE for whispered speech at any voicing threshold

========================================================================================================
44 findings survive all three requirements.
========================================================================================================
```
