# Attack on Experiment B — is it just F0?

```
====================================================================================================
ATTACK ROUND 3 — IS THE SPECTRAL FINDING JUST F0?
Slope estimated INSIDE neutral speech, where effort is ~constant.
====================================================================================================

--- alpha_ratio / Shouting ------------------------------------------------------------
speaker     slope dB/st      r  dF0 (st)  predicted  observed  explained
----------------------------------------------------------------------------------------------------
Chrisa           -0.690  -0.41     12.82      -8.84     -9.61        92%
Elena            -0.252  -0.15     11.08      -2.79    -10.97        25%
Fotis            -0.223  -0.15     15.84      -3.53    -12.53        28%
Gianna           -0.517  -0.21     10.53      -5.45    -12.65        43%
Giouli           -0.442  -0.20      8.77      -3.88    -16.36        24%
Irini            -0.478  -0.26      5.09      -2.43     -5.75        42%
Pan              -0.295  -0.20     15.10      -4.45     -8.40        53%
Synovia          -0.448  -0.22     10.99      -4.93    -16.94        29%
   median share of the observed effect explained by F0 alone: 36%
   -> F0 explains a substantial minority — must be reported

--- hammarberg / Shouting ------------------------------------------------------------
speaker     slope dB/st      r  dF0 (st)  predicted  observed  explained
----------------------------------------------------------------------------------------------------
Chrisa           -0.695  -0.23     12.82      -8.92    -14.03        64%
Elena            -0.198  -0.06     11.08      -2.19     -9.88        22%
Fotis            -0.654  -0.32     15.84     -10.36     -9.32       111%
Gianna           -0.690  -0.14     10.53      -7.27    -14.96        49%
Giouli            0.457   0.11      8.77       4.01    -14.97       -27%
Irini            -0.580  -0.19      5.09      -2.95     -3.85        77%
Pan              -0.110  -0.06     15.10      -1.66      1.52      -110%
Synovia          -0.164  -0.05     10.99      -1.80    -15.59        12%
   median share of the observed effect explained by F0 alone: 35%
   -> F0 explains a substantial minority — must be reported

--- alpha_ratio / Angry ------------------------------------------------------------
speaker     slope dB/st      r  dF0 (st)  predicted  observed  explained
----------------------------------------------------------------------------------------------------
Chrisa           -0.690  -0.41      4.38      -3.02     -4.32        70%
Elena            -0.252  -0.15      3.89      -0.98     -5.12        19%
Fotis            -0.223  -0.15     10.97      -2.44     -9.96        25%
Gianna           -0.517  -0.21      3.96      -2.05     -3.77        54%
Giouli           -0.442  -0.20      4.61      -2.04    -10.21        20%
Irini            -0.478  -0.26      0.84      -0.40     -3.81        11%
Pan              -0.295  -0.20      5.01      -1.48     -3.33        44%
Synovia          -0.448  -0.22      5.42      -2.43     -7.68        32%
   median share of the observed effect explained by F0 alone: 28%
   -> F0 does not account for it

--- alpha_ratio / Happy ------------------------------------------------------------
speaker     slope dB/st      r  dF0 (st)  predicted  observed  explained
----------------------------------------------------------------------------------------------------
Chrisa           -0.690  -0.41      8.07      -5.56     -3.88       143%
Elena            -0.252  -0.15      9.01      -2.27     -8.01        28%
Fotis            -0.223  -0.15      7.72      -1.72     -5.34        32%
Gianna           -0.517  -0.21      9.09      -4.70     -8.10        58%
Giouli           -0.442  -0.20      2.94      -1.30     -5.67        23%
Irini            -0.478  -0.26      1.56      -0.75     -2.59        29%
Pan              -0.295  -0.20      6.98      -2.06     -5.24        39%
Synovia          -0.448  -0.22      6.90      -3.09     -8.56        36%
   median share of the observed effect explained by F0 alone: 34%
   -> F0 explains a substantial minority — must be reported

--- h1_h2 / Scared ------------------------------------------------------------
speaker     slope dB/st      r  dF0 (st)  predicted  observed  explained
----------------------------------------------------------------------------------------------------
Chrisa            0.833   0.51      7.56       6.30     13.98        45%
Elena            -0.351  -0.27      5.73      -2.01      8.87       -23%
Fotis             0.095   0.12     11.79       1.12     10.95        10%
Gianna           -0.653  -0.26      4.26      -2.78     11.16       -25%
Giouli            0.065   0.03      1.63       0.11      4.27         2%
Irini            -0.313  -0.16      1.77      -0.56      3.39       -16%
Pan               0.251   0.32      9.57       2.40     11.22        21%
Synovia           0.373   0.28      4.49       1.67      4.63        36%
   median share of the observed effect explained by F0 alone: 6%
   -> F0 does not account for it

--- alpha_ratio / Whisper ------------------------------------------------------------
speaker     slope dB/st      r  dF0 (st)  predicted  observed  explained
----------------------------------------------------------------------------------------------------
Chrisa           -0.690  -0.41       nan        nan    -10.96       nan%
Elena            -0.252  -0.15       nan        nan     -5.54       nan%
Fotis            -0.223  -0.15       nan        nan     -5.69       nan%
Gianna           -0.517  -0.21       nan        nan     -5.82       nan%
Giouli           -0.442  -0.20       nan        nan     -7.19       nan%
Irini            -0.478  -0.26       nan        nan     -6.43       nan%
Pan              -0.295  -0.20       nan        nan     -5.67       nan%
Synovia          -0.448  -0.22       nan        nan     -7.51       nan%
   NOT TESTABLE for this cell (F0 not measurable).

====================================================================================================
SECOND FORM OF THE SAME ATTACK — partial correlation.
Across the 8 speakers, does the per-speaker F0 delta predict the
per-speaker spectral delta? If the two are locked together across
people, they are not independent observations about shouting.
====================================================================================================
   corr(dF0, dalpha_ratio) across 8 speakers = -0.12   -> not locked
   corr(dF0, dhammarberg) across 8 speakers = +0.14   -> not locked
```
