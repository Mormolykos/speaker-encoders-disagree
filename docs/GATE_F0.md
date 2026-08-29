# The F0 gate

```
====================================================================================================
THE F0 GATE — a descriptor may not move when only F0 moves
Envelope held fixed. F0 swept 110-320 Hz (18.5 semitones, the corpus range).
REJECT if the peak-to-peak swing exceeds 1.5 dB on ANY envelope.
====================================================================================================

descriptor                        flat        tilt12       formant    worst   verdict
----------------------------------------------------------------------------------------------------
RAW alpha_ratio                   5.06          8.97         11.95    11.95   REJECTED
RAW hammarberg                    0.31         17.33         11.83    17.33   REJECTED
ENV alpha q24                     4.07          8.89         11.17    11.17   REJECTED
ENV hammarberg q24                1.91         15.49          8.20    15.49   REJECTED
ENV tilt q24                      3.86          7.24         11.70    11.70   REJECTED
ENV c1k5k q24                     2.45          4.51          7.97     7.97   REJECTED
ENV alpha q32                     3.64          8.05         10.27    10.27   REJECTED
ENV hammarberg q32                2.24         10.83         10.70    10.83   REJECTED
ENV tilt q32                      3.31          6.08         10.07    10.07   REJECTED
ENV c1k5k q32                     1.82          3.25          6.27     6.27   REJECTED
HARM alpha                        0.04          4.24          2.17     4.24   REJECTED
HARM hammarberg                   0.05         16.77          9.70    16.77   REJECTED
HARM tilt                         0.05          2.94          2.41     2.94   REJECTED
HARM 1k5k-2k5k                    0.03          0.68          1.92     1.92   REJECTED
HARMOBS alpha 350                 0.03          0.40          2.20     2.20   REJECTED
HARMOBS tilt 350                  0.04          1.05          5.27     5.27   REJECTED
HARMOBS hamm 350                  0.02          0.07          5.21     5.21   REJECTED
HARMOBS alpha 400                 0.02          0.40          2.03     2.03   REJECTED
HARMOBS tilt 400                  0.03          1.14          5.39     5.39   REJECTED
HARMOBS hamm 400                  0.01          0.08          5.21     5.21   REJECTED
HFIT slope 350                    1.17          3.69          9.71     9.71   REJECTED
HFIT slope2 350                   1.04          2.28          7.50     7.50   REJECTED
ATLAS f0_med                     18.43         18.31         18.43    18.43   REJECTED
ATLAS f0_iqr                      0.19          0.22          0.19     0.22   ADMISSIBLE
ATLAS f0_slope                    0.19          0.00          0.00     0.19   ADMISSIBLE
ATLAS f0_perturb                  0.99          0.02          0.02     0.99   ADMISSIBLE
ATLAS amp_perturb                 0.30          0.12          0.13     0.30   ADMISSIBLE
ATLAS hnr                         8.62          9.91          9.92     9.92   REJECTED
ATLAS cpp                         9.35          7.75          3.62     9.35   REJECTED
ATLAS h1_h2                       6.70          0.12         15.54    15.54   REJECTED
ATLAS alpha_ratio                 5.29          8.94         12.09    12.09   REJECTED
ATLAS hammarberg                  0.16         17.36         11.74    17.36   REJECTED
ATLAS slope_0_500                 0.04          0.09          0.08     0.09   ADMISSIBLE
ATLAS slope_500_1500              0.01          0.01          0.01     0.01   ADMISSIBLE
ATLAS voiced_frac                 0.00          0.00          0.00     0.00   ADMISSIBLE
ATLAS voiced_run_med              0.00          0.00          0.00     0.00   ADMISSIBLE
ATLAS artic_rate                  0.00          0.00          0.00     0.00   ADMISSIBLE
ATLAS hb_1k2k_2k5k                0.12          0.47          1.16     1.16   ADMISSIBLE
ATLAS hb_400_1k                   0.09          0.22          1.65     1.65   REJECTED

SANITY CHECK ON THE GATE ITSELF
   the gate REJECTS both measures already known to be broken — it has
   the sensitivity to reject, so an ADMISSIBLE verdict means something.

ARTIFACT BUDGET — the honest output, replacing a pass/fail at a threshold
I chose arbitrarily. The number below is how many dB a descriptor can move
from PITCH ALONE. Any effect claimed on that descriptor must be read
against it, and a claim not several times larger than its budget is not a
claim.

descriptor                budget dB   source of the residual
----------------------------------------------------------------------------------------------------
ATLAS voiced_frac              0.00   harmonic spacing changes the band mean
ATLAS voiced_run_med           0.00   harmonic spacing changes the band mean
ATLAS artic_rate               0.00   harmonic spacing changes the band mean
ATLAS slope_500_1500           0.01   harmonic spacing changes the band mean
ATLAS slope_0_500              0.09   harmonic spacing changes the band mean
ATLAS f0_slope                 0.19   harmonic spacing changes the band mean
ATLAS f0_iqr                   0.22   harmonic spacing changes the band mean
ATLAS amp_perturb              0.30   harmonic spacing changes the band mean

BEST AVAILABLE: ATLAS voiced_frac, budget 0.00 dB.
   The measure it replaces, RAW alpha_ratio, has a budget of 11.95 dB.
   That is a 6x reduction in artifact, not an elimination.

   ON THE WORST CASE: the residual comes entirely from the FORMANT
   envelope — three narrow synthetic resonances (bandwidths 80-120 Hz)
   sampled by a comb that at 320 Hz has only two harmonics below 1 kHz.
   Real speech averaged over thousands of phrases has smeared formants,
   so the real budget is probably smaller. PROBABLY IS NOT MEASURED.
   The empirical version: extract the new descriptor on real NEUTRAL
   speech and correlate it with f0_med within speaker. An invariant
   descriptor correlates at zero. RAW alpha_ratio correlates at
   r = -0.05 to -0.41.

WHAT THIS GATE DOES NOT DO
   Passing means a descriptor is not an artifact of harmonic spacing.
   It does NOT mean the descriptor tracks vocal effort, that effort is
   separable from pitch in the corpus (it is not — zero F0 overlap), or
   that moving it changes what anyone hears. Those are separate and
   unanswered.
```
