# Trial manifest — FROZEN

Seed `20260828` · band **1.8–3.2 s** · enrollment adaptive (target 40, floor 20) · 8 impostor clips per impostor speaker.

Built before any encoder was loaded. Every encoder scores exactly these trials.

## Enrollment (neutral only, held out from all testing)

| speaker | enrolled | held-out neutral |
|---|---:|---:|
| Chrisa | 40 | 40 |
| Elena | 40 | 40 |
| Fotis | 40 | 40 |
| I01 | 40 | 40 |
| Gianna | 40 | 40 |
| Giouli | 40 | 40 |
| Giouli@el | 40 | 40 |
| Irini | 40 | 36 |
| I02 | 40 | 40 |
| I04 | 40 | 34 |
| I05 | 40 | 40 |
| Pan | 40 | 40 |
| Pan@el | 40 | 40 |
| I06 | 40 | 40 |
| I07 | 40 | 40 |
| I08 | 40 | 40 |
| Synovia | 40 | 40 |

## Trial counts

| analysis | condition | genuine | impostor | other |
|---|---|---:|---:|---:|
| A | Angry | 320 | 448 |  |
| A | Happy | 320 | 448 |  |
| A | NeutralHeldout | 316 | 448 |  |
| A | Scared | 320 | 448 |  |
| A | Shouting | 320 | 448 |  |
| A | Whisper | 320 | 448 |  |
| A_ext | NeutralHeldout | 0 | 512 |  |
| B | Angry | 320 | 730 |  |
| B | Happy | 320 | 679 |  |
| B | Scared | 320 | 764 |  |
| B | Shouting | 320 | 764 |  |
| B | Whisper | 320 | 842 |  |
| G | Angry | 80 | 80 | 80 |
| G | Happy | 80 | 80 | 80 |
| G | NeutralHeldout | 80 | 80 | 80 |
| G | Scared | 80 | 80 | 80 |
| G | Shouting | 80 | 80 | 80 |
| G | Whisper | 80 | 80 | 80 |

## Duration covariate (analysis B, same phrase)

| condition | pairs | mean Δ vs neutral (s) |
|---|---:|---:|
| Angry | 320 | +0.08 |
| Happy | 320 | +0.16 |
| Scared | 320 | +0.38 |
| Shouting | 320 | +0.80 |
| Whisper | 320 | +0.41 |

## Preprocessing arm

10773 of 11935 trials have an un-denoised twin on `<CORPUS_ORIGINAL>`. Those are scored a second time to test whether spectral denoising changes the identity measurement — the whisper literature reports that noise affects whispered speech more than modal speech, so this cannot be assumed neutral.

## EXCLUSIONS — reported, never substituted

| speaker | condition | stage | reason |
|---|---|---|---|
| I03 | Neutral | enrollment | only 34 in-band neutral clips; need 20+15 |