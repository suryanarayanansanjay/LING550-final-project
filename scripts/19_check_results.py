"""Stage 19. Check that the regenerated results match every number reported in the paper.
Prints one line per check and exits with an error if any check fails."""
import json, sys
import pandas as pd
from _common import C

T = C.TABLES
fails = 0


def check(label, got, want, tol=0.5):
    global fails
    ok = abs(float(got) - float(want)) <= tol
    fails += not ok
    print(f"{'OK  ' if ok else 'FAIL'} {label}: paper {want}, pipeline {got if isinstance(got, (int, str)) else round(float(got), 3)}")


# Vowels (Table 3, Sections 3B-3D)
vc = pd.read_csv(T / "vowel_comparison.csv", index_col=0)
TABLE3 = {"FLEECE": (18, 326, 2128, 119), "KIT": (16, 397, 1713, 71), "FACE": (18, 402, 1908, 104), "DRESS": (18, 490, 1758, 91),
          "TRAP": (17, 690, 1501, 148), "LOT": (16, 590, 1186, 98), "THOUGHT": (10, 578, 1099, 132), "GOAT": (19, 421, 934, 109),
          "FOOT": (9, 446, 1087, 104), "GOOSE": (18, 336, 1179, 111), "STRUT": (20, 563, 1297, 86), "NURSE": (19, 492, 1260, 117)}
for s, (n, f1, f2, dur) in TABLE3.items():
    r = vc.loc[s]
    check(f"{s} n", int(r.n), n, 0); check(f"{s} F1", r.F1, f1); check(f"{s} F2", r.F2, f2); check(f"{s} duration", r.dur, dur)
check("categories outside GA range", int(vc.outside_GA.sum()), 6, 0)
check("TRAP F2 SDs from GA", abs(vc.loc["TRAP", "sF2"]), 3.7, 0.05)
pil = pd.read_csv(T / "pillai.csv").set_index("pair")
for pair, want, ga in [("FLEECE-KIT", .74, .86), ("DRESS-TRAP", .80, None), ("TRAP-BATH", .72, None), ("FACE-KIT", .29, .70),
                       ("LOT-THOUGHT", .09, .85), ("STRUT-LOT", .13, .86)]:
    check(f"Pillai {pair}", pil.loc[pair, "pillai_me"], want, .0051)
    if ga: check(f"Pillai {pair} (GA)", pil.loc[pair, "pillai_GA"], ga, .0051)
check("LOT-THOUGHT F", pil.loc["LOT-THOUGHT", "F"], 1.14, .005)
check("STRUT-LOT F", pil.loc["STRUT-LOT", "F"], 2.53, .005)
tr = pd.read_csv(T / "trajectories.csv", index_col=0)
for s, g in [("FACE", 164), ("GOAT", 261), ("PRICE", 535), ("MOUTH", 319), ("CHOICE", 788)]:
    check(f"{s} glide (Hz)", tr.loc[s, "len_mean"], g)
RV = json.load(open(T / "results_vowels.json"))
check("FACE+GOAT glide", RV["traj_test"]["mono_mean"], 214); check("diphthong glide", RV["traj_test"]["diph_mean"], 539)
check("glide Welch t", RV["traj_test"]["t"], -7.63, .005); check("vs FLEECE/GOOSE t", RV["traj_vs_FLEECE_GOOSE"]["t"], -1.84, .005)
check("FLEECE/GOOSE glide", RV["traj_vs_FLEECE_GOOSE"]["FG_mean"], 307)
# Rhoticity (Section 3E, Table 4)
RR = json.load(open(T / "results_rhotic.json"))
for k, v, tol in [("baseline_F3_mean", 2162, 0), ("baseline_F3_sd", 147, 0), ("GA_er_F3", 1708, 0), ("threshold", 1935, 0), ("coda_n", 57, 0),
                  ("coda_rcol_n", 9, 0), ("coda_F3_mean", 2101, 0), ("coda_rcol_n_2000", 14, 0), ("coda_vs_base_t", -2.53, .005)]:
    check(k, RR[k], v, tol)
# Transcription patterns (Table 1)
pt = pd.read_csv(T / "transcription_patterns.csv").set_index("pattern")
for p, a, b in [("/t d/ → retroflex [ʈ ɖ]", 66, 112), ("GA flap /t d/ → not flapped", 12, 12), ("/θ ð/ → dental stop [t̪ d̪]", 12, 13),
                ("/w/ → [ʋ]", 13, 17), ("/v/ → [ʋ]", 16, 21), ("FACE/GOAT → monophthong [eː oː]", 34, 37)]:
    check(p, int(pt.loc[p, "count"]), a, 0); check(p + " (of)", int(pt.loc[p, "of"]), b, 0)
# IndE template (Section 3F)
TR = json.load(open(T / "results_template.json"))
check("closer to IndE", TR["closer"]["IndE"], 172, 0); check("closer to GA", TR["closer"]["GA"], 74, 0); check("ties", TR["closer"]["tie"], 54, 0)
check("exact IndE", TR["exact_IndE"], 219, 0); check("exact GA", TR["exact_GA"], 116, 0)
check("per-phone distance IndE (%)", 100 * TR["per_phone_IndE"], 9.6, .05); check("per-phone distance GA (%)", 100 * TR["per_phone_GA"], 24.0, .05)
fe = pd.read_csv(T / "inde_features.csv").set_index("feature")
for f, a, b in [("IndE monophthong [eː oː] → mine monophthong", 34, 36), ("IndE clear [l] → mine clear [l]", 82, 87),
                ("IndE dental [t̪ d̪] → mine dental", 20, 22), ("IndE [ʋ] → mine [ʋ]", 30, 40), ("IndE retroflex [ʈ ɖ] → mine retroflex", 72, 118),
                ("Unaspirated voiceless stops (VOT < 30 ms, singleton onsets)", 9, 45)]:
    check(f, int(fe.loc[f, "match"]), a, 0); check(f + " (of)", int(fe.loc[f, "of"]), b, 0)
lc = pd.read_csv(T / "length_contrasts.csv")
for (a, b, ma, mb, t) in [("THOUGHT", "LOT", 132, 98, 2.29), ("FLEECE", "KIT", 119, 71, 4.74), ("TRAP", "DRESS", 148, 91, 3.88)]:
    r = lc[(lc.a == a) & (lc.b == b)].iloc[0]
    check(f"{a}/{b} means", f"{r.mean_a}/{r.mean_b}" == f"{ma}/{mb}", True, 0); check(f"{a}/{b} t", r.t, t, .005)
orr = pd.read_csv(T / "onset_r_type.csv")
for ctx, typ, n in [("intervocalic onset /r/", "tap", 14), ("intervocalic onset /r/", "approximant", 8), ("intervocalic onset /r/", "weak/vocalic", 10),
                    ("cluster onset /r/ (after C)", "approximant", 14), ("cluster onset /r/ (after C)", "tap", 2), ("cluster onset /r/ (after C)", "weak/vocalic", 17)]:
    check(f"onset /r/ {ctx}: {typ}", int(((orr.context == ctx) & (orr.type == typ)).sum()), n, 0)
RF = json.load(open(T / "results_retroflex.json")); bp = {r["place"]: r for r in RF["by_place"]}
check("retroflex ΔF3", bp["retroflex"]["dF3"], -69); check("retroflex n", bp["retroflex"]["n"], 35, 0)
check("alveolar ΔF3", bp["alveolar"]["dF3"], 53); check("alveolar n", bp["alveolar"]["n"], 24, 0)
check("retroflex one-sample t", RF["retroflex_t"], -2.91, .005); check("Welch t", RF["welch_t"], -2.42, .005)
vs = pd.read_csv(T / "vot_summary.csv").set_index("place")
for p, m, n in [("p", 41, 19), ("t", 35, 10), ("k", 63, 16)]:
    check(f"VOT /{p}/ mean", vs.loc[p, "mean"], m); check(f"VOT /{p}/ n", vs.loc[p, "count"], n, 0)
print(f"\n{'All checks passed' if not fails else str(fails) + ' check(s) failed'}.")
sys.exit(1 if fails else 0)
