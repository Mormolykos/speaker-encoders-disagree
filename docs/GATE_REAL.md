# Empirical F0 gate

```
====================================================================================================
EMPIRICAL F0 GATE — correlation with pitch inside NEUTRAL speech
An F0-invariant descriptor correlates at zero. Lower |r| is better.
====================================================================================================

speaker        n  F0 range (st)      alpha_ratio       hammarberg     hb_1k2k_2k5k        hb_400_1k
----------------------------------------------------------------------------------------------------
Chrisa      1359       7.0-11.8           -0.411           -0.233           -0.118           -0.249
Elena       1360       9.0-14.0           -0.151           -0.064            0.027            0.025
Fotis       1359        0.5-9.2           -0.150           -0.321            0.107            0.069
Gianna      1360      10.4-14.1           -0.205           -0.138           -0.019            0.148
Giouli      1360      12.5-16.7           -0.200            0.109            0.044            0.082
Irini       1100       9.6-13.6           -0.255           -0.189           -0.110            0.001
Pan         1360       2.1-11.7           -0.202           -0.062           -0.037            0.059
Synovia     1360      11.0-15.3           -0.218           -0.045           -0.015            0.102

descriptor            median |r|   max |r|   synthetic budget dB   verdict
----------------------------------------------------------------------------------------------------
alpha_ratio                0.204     0.411                 11.95   incumbent — the measure being replaced
hammarberg                 0.124     0.321                 17.33   incumbent — the measure being replaced
hb_1k2k_2k5k               0.041     0.118                  1.92   PASSES — clearly less pitch-coupled than the incumbent
hb_400_1k                  0.075     0.249                  2.03   PASSES — clearly less pitch-coupled than the incumbent

Reference: median |r| for alpha_ratio is 0.204. A replacement must beat that.

REMINDER OF WHAT A PASS DOES NOT BUY
  Neutral F0 spans a few semitones; shouting is eleven above it, with
  ZERO overlap. Nothing here licenses attributing an effect to vocal
  effort rather than to pitch. That needs a different corpus or the
  intervention test, and neither exists yet.
```
