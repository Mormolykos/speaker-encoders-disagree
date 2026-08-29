# Attack on Experiment B

```
========================================================================================================
ATTACK ON EXPERIMENT B — trying to make the shouting result fail
========================================================================================================

CHECK A + B — CLIPPING AND CHANNEL, on the analysed copy (D:)
peak_db at 0.0 means the clip touches full scale. clip_frac is the
fraction of SAMPLES at full scale. floor_db is the 5th-percentile frame,
i.e. between words — the ROOM, which must not change when a person shouts.

speaker   cond          n  peak_db  %clip>0  clip_frac   rms_db  floor_db
--------------------------------------------------------------------------------------------------------
Chrisa    Neutral     150   -11.40      0.0     0.0000   -25.41    -55.83
Chrisa    Shouting    150    -3.32      0.0     0.0000   -16.28    -52.74
Chrisa    Whisper     150   -13.15      0.0     0.0000   -36.72    -57.95
Elena     Neutral     150   -14.75      0.0     0.0000   -29.68    -61.03
Elena     Shouting    150    -3.31      0.0     0.0000   -17.04    -48.04
Elena     Whisper     150   -16.20      0.0     0.0000   -39.52    -60.98
Gianna    Neutral     150   -18.35      0.0     0.0000   -32.66    -60.88
Gianna    Shouting    150    -3.31      0.0     0.0000   -17.07    -54.19
Gianna    Whisper     150   -15.57      0.0     0.0000   -39.60    -60.85
Giouli    Neutral     150   -13.43      0.0     0.0000   -26.75    -61.70
Giouli    Shouting    150    -3.31      0.0     0.0000   -17.15    -53.99
Giouli    Whisper     150   -16.86      0.0     0.0000   -35.24    -61.43
Synovia   Neutral     150    -9.33      0.0     0.0000   -24.15    -58.46
Synovia   Shouting    150    -3.31      0.0     0.0000   -17.29    -48.81
Synovia   Whisper     150   -15.90      0.0     0.0000   -39.00    -64.82
Fotis     Neutral     150    -9.52      0.0     0.0000   -25.67    -57.53
Fotis     Shouting    150    -3.32      0.0     0.0000   -16.94    -53.58
Fotis     Whisper     150   -19.11      0.0     0.0000   -40.43    -58.40
Pan       Neutral     150    -3.32      0.0     0.0000   -20.09    -53.34
Pan       Shouting    150    -3.32      0.0     0.0000   -16.47    -52.24
Pan       Whisper     150   -19.03      0.0     0.0000   -39.06    -60.99
Irini     Neutral     150   -20.79      0.0     0.0000   -34.95    -60.65
Irini     Shouting    150    -3.32      0.0     0.0000   -15.93    -45.89
Irini     Whisper     150   -19.11      0.0     0.0000   -39.88    -61.19

VERDICT A — clipping
   Synovia   Whisper    clips-at-fullscale   0.0% vs neutral   0.0%   excess  +0.0 points
   Synovia   Shouting   clips-at-fullscale   0.0% vs neutral   0.0%   excess  +0.0 points
   Pan       Whisper    clips-at-fullscale   0.0% vs neutral   0.0%   excess  +0.0 points
   Pan       Shouting   clips-at-fullscale   0.0% vs neutral   0.0%   excess  +0.0 points
   Irini     Whisper    clips-at-fullscale   0.0% vs neutral   0.0%   excess  +0.0 points
   Irini     Shouting   clips-at-fullscale   0.0% vs neutral   0.0%   excess  +0.0 points
   KILL CRITERION: excess > 2.0 points would mean the spectral findings
   are contaminated by distortion. Observed worst excess: +0.0
   -> clipping does not explain it

VERDICT B — channel drift, from the between-word noise floor
The room does not get louder when a person shouts. If it does here, the
gain or the microphone distance changed between takes.
speaker     shout-neutral  whisper-neutral
--------------------------------------------------------------------------------------------------------
Chrisa               3.08            -2.13
Elena               12.99             0.05
Gianna               6.69             0.04
Giouli               7.71             0.27
Synovia              9.64            -6.36
Fotis                3.95            -0.87
Pan                  1.10            -7.65
Irini               14.76            -0.54
   KILL CRITERION: any |drift| > 3 dB means the channel is not constant
   across conditions. Observed max: 14.76 dB
   -> CHANNEL IS NOT CONSTANT — spectral deltas confounded

CHECK C — DOES THE DENOISER MANUFACTURE THE EFFECT?
Same clips on <CORPUS_ORIGINAL>, un-denoised, un-trimmed.
speaker   cond          n  alpha D:  alpha H:    diff   hamm D:   hamm H:    diff
--------------------------------------------------------------------------------------------------------
Chrisa    Neutral      60     20.86     20.40    0.47     39.02     38.38    0.64
Chrisa    Shouting      0  too few twins — reported
Chrisa    Whisper      60      9.41      9.88   -0.47     22.23     24.11   -1.88
Elena     Neutral      60     15.97     15.95    0.02     29.51     29.47    0.04
Elena     Shouting      0  too few twins — reported
Elena     Whisper      60      8.86      9.50   -0.63     24.95     26.34   -1.39
Gianna    Neutral      60     19.07     19.06    0.01     33.76     33.71    0.05
Gianna    Shouting     60      6.95      6.93    0.01     20.37     20.44   -0.08
Gianna    Whisper      60     12.94     13.06   -0.12     31.95     32.12   -0.17
Giouli    Neutral      60     19.76     19.74    0.03     36.74     36.61    0.13
Giouli    Shouting      0  too few twins — reported
Giouli    Whisper      60     11.89     12.06   -0.17     34.81     35.23   -0.42
Synovia   Neutral      60     18.93     18.95   -0.02     34.61     34.59    0.02
Synovia   Shouting      0  too few twins — reported
Synovia   Whisper      60      9.61      9.89   -0.28     25.46     26.20   -0.74
Fotis     Neutral      60     22.38     22.45   -0.07     29.76     30.07   -0.31
Fotis     Shouting     60      8.74      8.72    0.03     21.36     21.35    0.01
Fotis     Whisper      60     13.83     14.63   -0.80     24.86     25.82   -0.96
Pan       Neutral      60     22.85     22.78    0.07     25.54     25.47    0.07
Pan       Shouting     60     13.89     13.87    0.02     27.26     27.28   -0.02
Pan       Whisper      60     16.30     16.59   -0.28     22.14     22.82   -0.68
Irini     Neutral      60     18.20     18.17    0.04     31.58     31.49    0.09
Irini     Shouting     60     11.56     11.49    0.07     26.55     26.52    0.03
Irini     Whisper      60      8.22      9.14   -0.92     16.02     18.30   -2.28

   The number that matters is the DELTA of deltas: does
   (shout - neutral) change between the processed and original copy?
speaker     alpha D: delta  alpha H: delta    change  hamm D: delta  hamm H: delta    change
--------------------------------------------------------------------------------------------------------
Gianna              -12.12          -12.13      0.01         -13.39         -13.27     -0.12
Fotis               -13.64          -13.73      0.09          -8.40          -8.72      0.32
Pan                  -8.96           -8.91     -0.05           1.72           1.81     -0.09
Irini                -6.65           -6.68      0.03          -5.03          -4.97     -0.06
   KILL CRITERION: if the delta changes by more than 25% between
   copies, the processing is a material confound. Worst: 5%
   -> processing does not explain it
```
