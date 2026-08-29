# Experiment B3 — TTS transfer gap

```
====================================================================================================
EXPERIMENT B3 — DOES A SYNTHESISER REPRODUCE PHONATION IT WAS SHOWN?
Human: real Greek, 1,360 phrases per state. TTS: 12 held-out probes,
conditioned on the SAME speaker's real clip of that state.
transfer = tts_delta / human_delta.  1.00 = fully reproduced, 0 = not at all.
====================================================================================================

--- Giouli@el / Shouting  (human n=1360 phrase pairs) ------------------------------
descriptor         human d           Giouli@el     Giouli@el-enref
----------------------------------------------------------------------------------------------------
f0_med              +7.359   +4.790 (+0.65x)   +6.808 (+0.93x)
f0_iqr              -0.786   +0.592 (  n/a )   +1.996 (  n/a )  [human effect < 3x null: no ratio]
f0_slope            +5.773   +0.373 (+0.06x)   -0.030 (-0.01x)
f0_perturb          -0.156   +0.018 (  n/a )   +0.108 (  n/a )  [human effect < 3x null: no ratio]
amp_perturb         -0.434   +0.160 (-0.37x)   +0.112 (-0.26x)
hnr                 +2.728   +1.193 (+0.44x)   +1.535 (+0.56x)  [no headline: no mic/room]
cpp                 +1.160   -0.529 (-0.46x)   -3.620 (-3.12x)  [no headline: no mic/room]
h1_h2               -7.683   -1.070 (+0.14x)   +3.192 (-0.42x)
alpha_ratio        -13.764   -7.069 (+0.51x)   -4.872 (+0.35x)
hammarberg         -14.558  -11.717 (+0.80x)   -6.713 (+0.46x)
slope_0_500         +0.040   +0.019 (+0.47x)   +0.017 (+0.42x)
slope_500_1500      +0.014   +0.005 (+0.33x)   +0.004 (+0.26x)
voiced_frac         +0.143   -0.128 (-0.89x)   +0.034 (+0.24x)
voiced_run_med      +0.208   +0.012 (+0.06x)   +0.007 (+0.03x)
artic_rate          -1.648   -1.105 (+0.67x)   +0.001 (-0.00x)

--- Giouli@el / Whisper  (human n=1358 phrase pairs) ------------------------------
descriptor         human d           Giouli@el     Giouli@el-enref
----------------------------------------------------------------------------------------------------
f0_med                             not measurable for whisper at any threshold
f0_iqr                             not measurable for whisper at any threshold
f0_slope                           not measurable for whisper at any threshold
f0_perturb                         not measurable for whisper at any threshold
amp_perturb         +1.859   +0.972 (+0.52x)   +0.707 (+0.38x)
hnr                 -2.276   -0.759 (+0.33x)   -1.177 (+0.52x)  [no headline: no mic/room]
cpp                 -7.396   -5.370 (+0.73x)   -6.018 (+0.81x)  [no headline: no mic/room]
h1_h2               -6.720   +5.574 (-0.83x)   +5.101 (-0.76x)
alpha_ratio         -5.340   +1.240 (-0.23x)   +2.830 (-0.53x)
hammarberg          +2.339   +4.157 (+1.78x)   +1.199 (+0.51x)
slope_0_500         -0.075   -0.028 (+0.37x)   -0.033 (+0.44x)
slope_500_1500      +0.008   -0.001 (-0.13x)   -0.003 (-0.38x)
voiced_frac         -0.461   -0.346 (+0.75x)   -0.189 (+0.41x)
voiced_run_med      -0.136   -0.068 (+0.50x)   -0.074 (+0.55x)
artic_rate          +0.218   -0.089 (  n/a )   +1.243 (  n/a )  [human effect < 3x null: no ratio]

--- Pan@el / Shouting  (human n=1360 phrase pairs) ------------------------------
descriptor         human d              Pan@el        Pan@el-enref
----------------------------------------------------------------------------------------------------
f0_med             +10.108   +7.055 (+0.70x)  +10.703 (+1.06x)
f0_iqr              -5.008   -3.140 (+0.63x)   -1.464 (+0.29x)
f0_slope            +1.877   -0.412 (-0.22x)   +0.269 (+0.14x)
f0_perturb          -0.964   -1.167 (+1.21x)   -0.352 (+0.36x)
amp_perturb         -0.649   -0.311 (+0.48x)   -0.007 (+0.01x)
hnr                 +6.230   +2.355 (+0.38x)   +2.799 (+0.45x)  [no headline: no mic/room]
cpp                 -1.622   -2.434 (+1.50x)   +0.256 (-0.16x)  [no headline: no mic/room]
h1_h2               +2.326   +4.895 (+2.10x)   -5.398 (-2.32x)
alpha_ratio         -3.043   -7.613 (+2.50x)   -9.969 (+3.28x)
hammarberg         +13.884   +0.379 (+0.03x)  -12.851 (-0.93x)
slope_0_500         +0.009   +0.006 (+0.59x)   +0.038 (+4.09x)
slope_500_1500      +0.009   +0.010 (+1.22x)   +0.007 (+0.86x)
voiced_frac         +0.268   +0.143 (+0.54x)   +0.194 (+0.72x)
voiced_run_med      +0.398   +0.032 (+0.08x)   +0.040 (+0.10x)
artic_rate          -3.885   -0.432 (+0.11x)   +0.284 (-0.07x)

--- Pan@el / Whisper  (human n=1360 phrase pairs) ------------------------------
descriptor         human d              Pan@el        Pan@el-enref
----------------------------------------------------------------------------------------------------
f0_med                             not measurable for whisper at any threshold
f0_iqr                             not measurable for whisper at any threshold
f0_slope                           not measurable for whisper at any threshold
f0_perturb                         not measurable for whisper at any threshold
amp_perturb         +1.667   +2.198 (+1.32x)   +1.777 (+1.07x)
hnr                 -1.526   -2.557 (+1.68x)   +0.981 (-0.64x)  [no headline: no mic/room]
cpp                -10.047   -8.290 (+0.83x)   -7.524 (+0.75x)  [no headline: no mic/room]
h1_h2               -0.356   -8.843 (  n/a )   +2.697 (  n/a )  [human effect < 3x null: no ratio]
alpha_ratio         -3.881  -10.345 (+2.67x)   -5.621 (+1.45x)
hammarberg          +9.995   -3.022 (-0.30x)   -2.531 (-0.25x)
slope_0_500         -0.068   -0.018 (+0.27x)   -0.037 (+0.55x)
slope_500_1500      +0.010   +0.012 (+1.10x)   +0.003 (+0.28x)
voiced_frac         -0.499   -0.343 (+0.69x)   -0.110 (+0.22x)
voiced_run_med      -0.064   -0.050 (+0.77x)   -0.027 (+0.41x)
artic_rate          -3.749   -3.024 (+0.81x)   +0.666 (-0.18x)

====================================================================================================
HB5 — the vocal-effort descriptors, averaged over speakers and reference
languages. HB5 predicted transfer < 1: the synthesiser moves these less
than the human does. A value at or above 1 FALSIFIES it for that row.
====================================================================================================
Median, not mean: with 4 cells a single unstable ratio would carry the
row. Per-speaker values are shown because the two speakers DISAGREE and
averaging over a disagreement would hide it.

state     descriptor      median   n                          per cell   reading
----------------------------------------------------------------------------------------------------
Shouting  alpha_ratio       1.51   4           +0.51 +0.35 +2.50 +3.28   OVERSHOOTS the human  ** UNSTABLE, spread 2.9 across cells **
Shouting  h1_h2            -0.14   4           +0.14 -0.42 +2.10 -2.32   NOT reproduced  ** UNSTABLE, spread 4.4 across cells **
Shouting  hammarberg        0.24   4           +0.80 +0.46 +0.03 -0.93   NOT reproduced  ** UNSTABLE, spread 1.7 across cells **
Whisper   alpha_ratio       0.61   4           -0.23 -0.53 +2.67 +1.45   partly reproduced  ** UNSTABLE, spread 3.2 across cells **
Whisper   h1_h2            -0.79   2                       -0.83 -0.76   NOT reproduced
Whisper   hammarberg        0.13   4           +1.78 +0.51 -0.30 -0.25   NOT reproduced  ** UNSTABLE, spread 2.1 across cells **

ABSOLUTE SHORTFALL — human delta minus TTS delta, in the descriptor's own
units. This does not explode when the human effect is small, so it is the
safer form of the specification.

state     descriptor    speaker         human      tts  shortfall
----------------------------------------------------------------------------------------------------
Shouting  alpha_ratio   Giouli        -13.764   -7.069     -6.695
Shouting  alpha_ratio   Giouli        -13.764   -4.872     -8.892
Shouting  alpha_ratio   Pan            -3.043   -7.613     +4.570
Shouting  alpha_ratio   Pan            -3.043   -9.969     +6.926
Shouting  h1_h2         Giouli         -7.683   -1.070     -6.612
Shouting  h1_h2         Giouli         -7.683   +3.192    -10.874
Shouting  h1_h2         Pan            +2.326   +4.895     -2.569
Shouting  h1_h2         Pan            +2.326   -5.398     +7.724
Shouting  hammarberg    Giouli        -14.558  -11.717     -2.841
Shouting  hammarberg    Giouli        -14.558   -6.713     -7.845
Shouting  hammarberg    Pan           +13.884   +0.379    +13.506
Shouting  hammarberg    Pan           +13.884  -12.851    +26.735
Whisper   alpha_ratio   Giouli         -5.340   +1.240     -6.580
Whisper   alpha_ratio   Giouli         -5.340   +2.830     -8.170
Whisper   alpha_ratio   Pan            -3.881  -10.345     +6.464
Whisper   alpha_ratio   Pan            -3.881   -5.621     +1.739
Whisper   h1_h2         Giouli         -6.720   +5.574    -12.294
Whisper   h1_h2         Giouli         -6.720   +5.101    -11.822
Whisper   hammarberg    Giouli         +2.339   +4.157     -1.818
Whisper   hammarberg    Giouli         +2.339   +1.199     +1.140
Whisper   hammarberg    Pan            +9.995   -3.022    +13.016
Whisper   hammarberg    Pan            +9.995   -2.531    +12.526

That shortfall is the per-descriptor specification a post-processor has
to close. It rests on 12 sentences and 2 speakers, it carries no
interval, and where the two speakers disagree it carries no claim.
```
