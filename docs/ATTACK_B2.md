# Attack on Experiment B — channel probe

```
====================================================================================================
ATTACK ROUND 2 — is the CHANNEL constant across conditions?
Both probes are gain-invariant band DIFFERENCES, so the -3.3 dBFS
normalisation on shouted clips cannot move either of them.
====================================================================================================

B1 — NOISE-FLOOR SPECTRAL TILT (dB). The room does not change shape when
a person shouts. Movement here means the microphone or the room did.
speaker      Neutral  Shouting   Whisper   shout-neu   whis-neu
----------------------------------------------------------------------------------------------------
Chrisa         14.49     15.92     13.80        1.42      -0.69
Elena          13.05     14.77     13.52        1.73       0.47
Gianna         14.71     13.24     14.38       -1.47      -0.33
Giouli         15.04     10.51     13.63       -4.54      -1.42
Synovia        15.14     12.35     12.71       -2.79      -2.42
Fotis          18.01     18.99     21.49        0.97       3.47
Pan            19.69     18.33     19.91       -1.35       0.22
Irini          16.49     12.85     13.49       -3.64      -3.00
   KILL CRITERION: |shift| > 3 dB indicates the channel changed.
   Observed max: 4.54 dB  ->  CHANNEL CHANGED — spectral deltas confounded

B2 — PROXIMITY BAND on voiced frames (dB, <200 Hz minus 200-1000 Hz).
Moving closer to a directional mic raises this. So does lowering vocal
effort. This probe CANNOT separate those two and is reported for size only.
speaker      Neutral  Shouting   Whisper   shout-neu   whis-neu
----------------------------------------------------------------------------------------------------
Chrisa          6.66    -22.44      1.33      -29.10      -5.33
Elena          -7.69    -22.56     -0.76      -14.87       6.93
Gianna         -4.47    -20.69      1.36      -16.21       5.83
Giouli        -13.59    -23.38      3.27       -9.79      16.85
Synovia        -9.20    -15.28      0.45       -6.08       9.65
Fotis           5.07    -22.62     -1.04      -27.69      -6.11
Pan            -2.86    -26.07     -4.33      -23.21      -1.46
Irini          -3.43    -18.40     -1.89      -14.97       1.54

READ B2 CAREFULLY. If shouting shows a LOWER proximity band, that is what
both 'backed away from the mic' and 'raised vocal effort' predict. It
resolves nothing by itself. Only B1 speaks to the channel.
```
