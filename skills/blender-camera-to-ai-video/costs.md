# What each test cost

Every figure was read off the tool's own screen, log or billing page in December 2026, unless it is marked
otherwise. Credits are each platform's own credits; this page does not convert them to money. "List" is the
struck-through price Dreamina shows next to the price it charges.

## Dreamina (credits)

| Gen | Settings | Charged | List |
|---|---|---|---|
| **HappyWan, ran** | 480p, 20 s, 15 refs incl. the previs video | **720** | - |
| HappyWan, quote only | same gen at 720p | - | quoted 1,560 |
| **Seedance 2.5, ran** | 720p, 20 s, 15 refs incl. the previs video, Unlimited on | **0** | **3,400** |
| Seedance 2.5 Flash, quote only | 480p, 20 s, no video ref | 420 | - |
| Seedance 2.5 Flash, quote only | 480p, 20 s, with the previs video ref | 840 | - |
| Seedance 2.5 Flash, quote only | 480p, 15 s, no refs | 315 | 420 |
| Seedance 2.5, quote only | 480p, 15 s, no refs, Unlimited off | 585 | - |
| Seedance 2.5, quote only | 720p, 15 s, no refs, Unlimited on | 0 | 1,275 |
| Seedance 2.5, quote only | 720p, 20 s, no refs, Unlimited on | 0 | 1,700 |

- The Seedance 2.5 run used the HappyWan prompt, character for character.
- At 720p, HappyWan was quoted 1,560 and Seedance 2.5 lists at 3,400: about 2.2 times cheaper.
- A video reference doubles Dreamina's price (Flash: 420 to 840).

## Higgsfield (credits)

| Gen | Credits | Notes |
|---|---|---|
| MAGI-2, 20 s, previs + 2 pictures | 50 | 2.5 credits per second |
| Seedance 2.0 Fast, 15 s | 15 | The run that went out with only 2 references (a mistake) |
| MAGI-2, 4 s jump re-run, previs + 4 pictures | 10 | 5 s would have cost 12.5 |
| MAGI-2, 30 s, pictures only, no previs | 75 | **Inferred, not read off a screen**: 150 at the start, 0 left, 2.5 credits/s x 30 s |
| **Total** | **150** | MAGI-2 alone = 50 + 10 + 75 = 135 |

## MiniMax H3, RunPod (money, from RunPod billing)
- 6 pods over two days, 4.65 GPU hours billed: **$9.05** ($8.98 GPU + $0.07 disk).
- Per pod: $1.89, $1.58, $0.50, $0.26, $0.71, $4.11.
- All of it went to tuning H3 steps, references and seeds for this one shot.

## MiniMax H3, Colab (compute units)
- Colab's own rates: L4 2.73 CU/h, A100 9.59 CU/h.
- The final run: 4 chained clips on an A100, 1344x768, 30 steps, no turbo.

| Clip | Length | GPU minutes | About |
|---|---|---|---|
| o1 | 5 s (124 frames) | 37.1 | 5.9 CU |
| o2 | 5 s (124 frames) | 33.7 | 5.4 CU |
| o3 | 5 s (124 frames) | 33.8 | 5.4 CU |
| o4 | 5.6 s (141 frames) | 40.7 | 6.5 CU |
| **Total** | 20.5 s | **145.3** | 23.2 CU |

- **Measured session total: 23.6 CU** (59.12 down to 35.50, including setup). Wall time about 2 h 40 min.
- About 1-1.5 CU more was lost on an earlier L4 run that died on a tunnel error before it generated anything.
