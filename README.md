# Monophthongs, mergers, and missing /r/

**An acoustic comparison of Tamil-influenced Indian English with General American English**

Sanjay Suryanarayanan · LING 450/550 Introduction to Linguistic Phonetics, University of Washington · Final Project (Option 1), December 2026

📄 **Paper:** [paper/SuryanarayananSanjay_FinalPaper.pdf](paper/SuryanarayananSanjay_FinalPaper.pdf)

This repository contains the recording, data, code and figures behind the paper. I recorded myself reading the 300 course sentences *I say ___ again* and compared my speech with General American English (GA) and with Standard Indian English (IndE). I am a first-language Tamil speaker who grew up in South India and went to English-medium schools. The pipeline goes from the WAV file to every table, figure and number in the paper, and a final check compares its output with the values reported in the paper.

## Main findings

| | Result |
|---|---|
| Rhoticity | Largely non-rhotic: 9 of 57 postvocalic /r/ tokens (15.8%) have F3 below the 1935 Hz criterion |
| FACE, GOAT | Monophthongs [eː oː]: mean glide 214 Hz, against 539 Hz for PRICE, MOUTH and CHOICE |
| LOT, THOUGHT | Merged in quality (Pillai = 0.09; GA 0.85); THOUGHT is longer (132 vs 98 ms) |
| TRAP, BATH | TRAP is a central [a] (F2 429 Hz lower than GA); BATH words have a separate back [ɑː] |
| Consonants | [ʋ] for /w v/, retroflex [ʈ ɖ] for /t d/ (61% of eligible words), dental [t̪ d̪] for /θ ð/ |
| Word level | 172 of 300 words are closer to the IndE form than the GA form; per-phone distance 9.6% to IndE vs 24.0% to GA |
| Departures from IndE | Aspirated voiceless stops (80%), STRUT overlaps LOT, intervocalic /r/ is more often a tap than an approximant |
| Retroflexion | Vowels lower F3 into [ʈ ɖ] (−69 Hz) but not into [t d] (+53 Hz); Welch *t* = −2.42, *p* = .021 |

## Repository layout

```
├── data/
│   ├── recording/SuryanarayananSanjay.flac  the recording (mono, 44.1 kHz, 16-bit, 10 min; lossless FLAC)
│   ├── wordlist/words.txt                   the 300 target words in list order
│   └── dictionaries/inde_additions.dict     5 hand entries missing from the MFA IndE dictionary
├── scripts/                                 the pipeline, stages 00-19 (below)
├── results/
│   ├── SuryanarayananSanjay_aligned.TextGrid   open with the recording in Praat
│   ├── SuryanarayananSanjay_FP_data.xlsx       data workbook (16 sheets) used in the paper
│   ├── tables/                                 CSV and JSON outputs of every analysis
│   └── figures/                                Figures 1-8 (PDF and PNG)
├── paper/                                   the paper (PDF)
├── fonts/                                   Charis SIL, used in the figures (SIL Open Font License)
├── config.py                                paths and analysis settings
├── run_all.sh                               runs every stage in order
├── requirements.txt                         Python packages (analysis)
└── environment-mfa.yml                      conda environment for the forced aligner
```

The recording is stored as FLAC to stay under GitHub's file size limits. FLAC is lossless: the samples are identical to the original WAV, and Praat opens the file directly (stage 3 writes a WAV copy for the aligner). The TextGrid has six tiers for the target words: `word`, `GA (MFA)`, `IndE (MFA)`, `IPA phones`, `IPA word` and `list item`. The workbook README sheet describes each sheet.

## Reproducing the results

Everything in `results/` can be regenerated from the recording. The full run takes under 10 minutes on a laptop.

**1. Forced aligner** (stage 4 only). Install [Montreal Forced Aligner](https://montreal-forced-aligner.readthedocs.io) 3.4.3 with conda:

```bash
conda env create -f environment-mfa.yml
```

**2. Python packages** (all other stages; Python 3.12 or later):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**3. Run the pipeline:**

```bash
MFA_RUN="conda run -n mfa" ./run_all.sh
```

Stage 0 downloads the MFA acoustic model, the MFA pronunciation dictionaries (pinned to the version used here) and the Hillenbrand et al. (1995) vowel data into `resources/`, and checks their SHA-256 sums. These files are not redistributed in this repository. To rerun only the analysis after a first full run, use `./run_all.sh --from 5`.

The last stage, `19_check_results.py`, compares 136 values (vowel means, Pillai scores, glide, rhoticity, transcription counts, template distances, VOT and the IndE tests) with the numbers reported in the paper and stops with an error if any differ. A fresh run reproduces the TextGrid byte for byte and the workbook cell for cell.

The workbook is written with formulas. Excel and LibreOffice calculate them when the file is opened; the copy in `results/` was saved after recalculation in LibreOffice.

## Pipeline

| Stage | Script | What it does |
|---|---|---|
| 0 | `00_download_resources.sh` | Downloads the MFA model and dictionaries and the Hillenbrand data |
| 1 | `01_segment.py` | Splits the recording at pauses of 0.3 s or more into 300 chunks |
| 2 | `02_check_labels.py` | Optional diagnostic: recognises chunks with PocketSphinx to find retakes and merged or split sentences |
| 3 | `03_prepare_mfa.py` | Corrected chunk-to-word mapping, MFA input, and the GA, IndE and combined dictionaries |
| 4 | `04_align.sh` | MFA 3.4.3 alignment with the combined, GA-only and IndE-only dictionaries |
| 5 | `05_measure_vowels.py` | Lexical set of each stressed vowel; F1-F3 at 20, 50 and 80% |
| 6 | `06_measure_vot.py` | VOT of word-initial voiceless stops |
| 7 | `07_rhoticity.py` | F3 in every postvocalic /r/ context, the no-/r/ baseline and the r-colouring criterion |
| 8 | `08_narrow_transcription.py` | Narrow IPA: aspiration (VOT), r-colouring (F3), FACE/GOAT glide, nasalization, stress |
| 9 | `09_vowel_analysis.py` | Lobanov normalization, comparison with GA, Pillai scores, glide |
| 10 | `10_write_textgrid.py` | The six-tier TextGrid |
| 11 | `11_transcription_patterns.py` | Counts of each pattern against GA; VOT summary |
| 12 | `12_inde_template_distance.py` | Levenshtein distance from my transcription to the GA and IndE forms |
| 13 | `13_inde_feature_agreement.py` | Agreement with each feature of the IndE template |
| 14 | `14_length_contrasts.py` | Long and short vowel durations |
| 15 | `15_onset_r_type.py` | Onset /r/ as approximant, tap or weak |
| 16 | `16_retroflex_F3.py` | F3 lowering into retroflex and alveolar closures |
| 17 | `17_figures.py` | Figures 1-8 |
| 18 | `18_build_workbook.py` | The data workbook |
| 19 | `19_check_results.py` | Checks the results against the paper |

## Methods in brief

- **Alignment:** MFA 3.4.3, `english_mfa` acoustic model v3.1.0, beam 100, retry beam 400. The combined alignment picks the dictionary variant (GA or IndE) that best fits each word; the GA-only and IndE-only alignments give the two reference transcriptions.
- **Formants:** Praat 6.1.38 through Parselmouth 0.4.7, Burg LPC, 5 formants, 5000 Hz ceiling, 25 ms window, 5 ms step. Vowels shorter than 40 ms and the two retakes are excluded from vowel summaries.
- **GA reference:** the 45 men of Hillenbrand et al. (1995). Both data sets are Lobanov-normalized; a vowel is outside the GA range if it is more than 2 GA between-speaker SDs from the GA mean.
- **Rhoticity:** 10th percentile of F3 in the interval, dropping frames where F3 is within 150 Hz of F2. Criterion 1935 Hz, the midpoint between my no-/r/ baseline (2162 Hz) and GA [ɝ] (1708 Hz).
- **Transcription rules:** VOT of 30 ms or more counts as aspirated; FACE and GOAT with glide below 423 Hz are transcribed [eː oː]; onset /r/ is an approximant if F3 is below 1935 Hz, otherwise a tap if intensity dips by at least 5 dB for no more than 45 ms.

All settings are in `config.py`.

## Citation

> Suryanarayanan, S. (2026). *Monophthongs, mergers, and missing /r/: An acoustic comparison of Tamil-influenced Indian English with General American English* [Final project, LING 450/550, University of Washington].

## Licence

- Code (`scripts/`, `config.py`, `run_all.sh`): MIT, see `LICENSE`.
- Recording and derived data (`data/`, `results/`, `paper/`): [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The recording is my own voice; please cite the paper if you use it.
- Charis SIL fonts: SIL Open Font License 1.1 (`fonts/OFL.txt`).
- Downloaded at run time and not included: MFA models and dictionaries ([mfa-models](https://github.com/MontrealCorpusTools/mfa-models)); Hillenbrand et al. (1995) data from the [phonTools](https://cran.r-project.org/package=phonTools) R package.

## References

- Hillenbrand, J., Getty, L. A., Clark, M. J., & Wheeler, K. (1995). Acoustic characteristics of American English vowels. *JASA, 97*(5), 3099-3111.
- McAuliffe, M., Socolof, M., Mihuc, S., Wagner, M., & Sonderegger, M. (2017). Montreal Forced Aligner: Trainable text-speech alignment using Kaldi. *Proceedings of Interspeech 2017*, 498-502.
- Jadoul, Y., Thompson, B., & de Boer, B. (2018). Introducing Parselmouth: A Python interface to Praat. *Journal of Phonetics, 71*, 1-15.
- Boersma, P., & Weenink, D. (2021). Praat: Doing phonetics by computer (Version 6.1.38) [Computer software]. https://www.praat.org
