#!/usr/bin/env python3
"""SAVGS revision — validator vFinal (final package revision 2026-12-26).
Checks the final PRISMA chain (166/81/85/55/30/2/28), the 3,031-record ledger,
S4/S6 bibliographic consistency (28 studies), the 140-row S5 appraisal dataset and
its aggregates, the automation re-scan artifacts, the dated update-search payloads, and the
PLOS figure assets.
Run: python3 validate_counts_vFinal.py [--mode proof|submission]
"""
import csv, json, re, sys
from pathlib import Path
from collections import Counter

PROJECT = Path(__file__).resolve().parents[1]
DATA = PROJECT / "data"
AUDIT = PROJECT / "audit"
MAN = PROJECT / "manuscript" / "SAVGS_systematic_review.tex"
SUP = PROJECT / "supplementary"

args = sys.argv[1:]
mode = None
if "--mode" in args:
    mode = args[args.index("--mode") + 1]
tex_head = MAN.read_text(encoding="utf-8")[:4000] if MAN.is_file() else ""
auto = "submission" if "\\previewfiguresfalse" in tex_head else "proof"
if mode not in ("proof", "submission"):
    mode = auto
print(f"validator mode: {mode} (auto-detected: {auto})")
tex = MAN.read_text(encoding="utf-8") if MAN.is_file() else ""

passed = failed = 0
def check(name, cond, detail=""):
    global passed, failed
    if cond: passed += 1; print(f"PASS  {name} {detail}")
    else: failed += 1; print(f"FAIL  {name} {detail}")

def rows(p):
    with open(p, encoding="utf-8-sig") as f: return list(csv.DictReader(f))

# ---------- 1. final flow identities ----------
fc = json.load(open(f"{DATA}/flow_counts_vFinal.json"))
ident = fc["identification"]
db = sum(ident["databases_and_search_interfaces"].values())
om = sum(ident["other_methods"].values())
check("flow: db+other = 6,470", db + om == 6470, f"({db}+{om})")
check("flow: 6470-4-3435 = 3031",
      6470 - fc["entries_not_ingested_no_metadata"] - fc["duplicates_removed"] == fc["records_after_deduplication"])
at = fc["automation_triage"]
check("flow: 77+2895 = 2972", at["kept_by_automation"] + at["flagged_ineligible"] == at["records_through_stage_a"])
check("flow: 2895-27-3 = 2865 never screened",
      at["flagged_ineligible"] - at["recovered_by_targeted_gap_audit"] - at["recovered_by_automation_rescan_2026_12_20"] == at["never_reviewer_screened"])
check("flow: 77+27+59+3 = 166 screened",
      at["kept_by_automation"] + at["recovered_by_targeted_gap_audit"] + at["sup02_ingested_post_stage_a"] + at["recovered_by_automation_rescan_2026_12_20"] == fc["records_reviewer_screened"]["total"])
tar = fc["records_excluded_title_abstract"]
check("flow: E1+E2+E5+E3 = 81",
      tar["E1"] + tar["E2"] + tar["E5"] + tar["E3"] == tar["total"],
      str(tar))
check("flow: 166-81 = 85 sought",
      fc["records_reviewer_screened"]["total"] - fc["records_excluded_title_abstract"]["total"] == fc["reports_sought_for_retrieval"])
check("flow: 85-55 = 30 assessed",
      fc["reports_sought_for_retrieval"] - fc["reports_not_retrieved"] == fc["reports_assessed_for_eligibility"])
check("flow: 30-2 = 28 included",
      fc["reports_assessed_for_eligibility"] - fc["reports_excluded_full_text"] == fc["studies_included"]["total"])
check("flow: 19+9 = 28", fc["studies_included"]["direct"] + fc["studies_included"]["contextual"] == fc["studies_included"]["total"])

# ---------- 2. ledger ----------
rl = rows(f"{DATA}/record_level_dispositions_vFinal.csv")
check("ledger: 3,031 rows", len(rl) == 3031, f"({len(rl)})")
disp = Counter(r["final_disposition"] for r in rl)
check("ledger: automation-excluded = 2,865", disp["automation_excluded_not_reviewer_screened"] == 2865, str(disp))
check("ledger: TA-excluded = 81", disp["excluded_title_abstract"] == 81)
check("ledger: sought-not-retrieved = 55", disp["report_sought_not_retrieved"] == 55)
check("ledger: FT-excluded = 2", disp["excluded_full_text"] == 2)
check("ledger: included = 28", disp["included_study"] == 28)
check("ledger: totals 2865+81+2+28+55 = 3031",
      disp["automation_excluded_not_reviewer_screened"] + disp["excluded_title_abstract"] + disp["excluded_full_text"] + disp["included_study"] + disp["report_sought_not_retrieved"] == 3031)
ta_dec = Counter(r["ta_decision"] for r in rl if str(r["ta_screened"]).lower().startswith("yes"))
check("ledger: screened = 166", sum(ta_dec.values()) == 166, f"({sum(ta_dec.values())})")
inc = ta_dec["INCLUDE-D"] + ta_dec["INCLUDE-R"] + ta_dec["INCLUDE-C"]
check("ledger: T/A includes = 85", inc == 85, f"({inc})")
check("ledger: exclusions 74/4/2/1", (ta_dec["E1"], ta_dec["E2"], ta_dec["E5"], ta_dec["E3"]) == (74, 4, 2, 1),
      str((ta_dec["E1"], ta_dec["E2"], ta_dec["E5"], ta_dec["E3"])))
check("ledger: S-26/S-27/S-28 study ids present",
      {r["study_id"] for r in rl if r["study_id"] in ("S-26", "S-27", "S-28")} == {"S-26", "S-27", "S-28"})
sup = [r for r in rl if r["record_id"] >= "R-2973"]
check("ledger: 59 SUP-02 records present", len(sup) == 59, f"({len(sup)})")
automation_audit = rows(DATA / "automation_check_27.csv")
check("ledger: targeted audit has 27 rows", len(automation_audit) == 27)
mr = rows(f"{DATA}/master_records_vFinal.csv")
check("master: 3,031 rows", len(mr) == 3031)

# ---------- 3. SUP-02 audit ----------
sa = rows(AUDIT / "sup02_record_audit.csv")
c = Counter(r["disposition"] for r in sa)
check("sup02: 82 rows = 59/19/4", len(sa) == 82 and (c["new_record"], c["duplicate_of_existing"], c["not_ingested"]) == (59, 19, 4))

# ---------- 4. S4-S6 consistency (final) ----------
s4 = rows(SUP / "S4_extraction_vFinal.csv")
s6 = {r["study_id"]: r for r in rows(DATA / "reference_ledger.csv")}
check("s4: 28 studies", len(s4) == 28, f"({len(s4)})")
mism = []
for r in s4:
    led = s6[r["study_id"]]
    cit = r["citation"].lower()
    if led["year"] not in cit: mism.append((r["study_id"], "year"))
check("s4: citation years match verified ledger", not mism, str(mism[:4]))
tiers = Counter(r["validation_tier"] for r in s4)
check("s4: tiers 23/3/2", (tiers["T1"], tiers["T2"], tiers["T3"]) == (23, 3, 2), str(dict(tiers)))
cls = Counter(r["evidence_class"].strip().lower().split(" (")[0] for r in s4)
check("s4: classes 19 direct + 9 contextual", (cls["direct"], cls["contextual"]) == (19, 9), str(dict(cls)))
check("s4: 23 fields", len(s4[0]) == 23, f"({len(s4[0])} fields)")
check("s4: S-08 up-to-41% present", "up to 41%" in s4[[r["study_id"] for r in s4].index("S-08")]["quantitative_results_with_units"])
check("s4: no 'p.?' placeholders", all("p.?" not in r["quantitative_results_with_units"] and "p.?" not in r["evidence_location"] for r in s4))
check("s4: no 'author sign-off ... pending'", all("pending" not in r["verification_status"].lower().replace("pending full-text", "") or "pending" not in r["verification_status"].lower() for r in s4))

# ---------- 5. S5 row-level appraisal dataset ----------
s5 = rows(SUP / "S5_appraisal_vFinal.csv")
check("s5: 140 rows", len(s5) == 140, f"({len(s5)})")
pairs = Counter((r["study_id"], r["domain"]) for r in s5)
check("s5: 28 studies x 5 domains, one row each",
      len(pairs) == 140 and all(v == 1 for v in pairs.values()) and len({k[0] for k in pairs}) == 28)
agg = {d: Counter() for d in ["D1", "D2", "D3", "D4", "D5"]}
for r in s5:
    agg[r["domain"]][r["rating"]] += 1
check("s5: D1 28 Yes", agg["D1"]["Yes"] == 28)
check("s5: D2 23 Yes / 5 Partial", (agg["D2"]["Yes"], agg["D2"]["Partial"], agg["D2"]["No"]) == (23, 5, 0))
check("s5: D3 23/3/2", (agg["D3"]["T1"], agg["D3"]["T2"], agg["D3"]["T3"]) == (23, 3, 2))
check("s5: D4 23 Yes / 5 Partial", (agg["D4"]["Yes"], agg["D4"]["Partial"], agg["D4"]["No"]) == (23, 5, 0))
check("s5: D5 11 Yes / 14 Partial / 3 No", (agg["D5"]["Yes"], agg["D5"]["Partial"], agg["D5"]["No"]) == (11, 14, 3))
d2p = sorted(r["study_id"] for r in s5 if r["domain"] == "D2" and r["rating"] == "Partial")
d4p = sorted(r["study_id"] for r in s5 if r["domain"] == "D4" and r["rating"] == "Partial")
d5n = sorted(r["study_id"] for r in s5 if r["domain"] == "D5" and r["rating"] == "No")
t2 = sorted(r["study_id"] for r in s5 if r["domain"] == "D3" and r["rating"] == "T2")
t3 = sorted(r["study_id"] for r in s5 if r["domain"] == "D3" and r["rating"] == "T3")
check("s5: D2 partial = S-01,S-02,S-20,S-22,S-25", d2p == ["S-01", "S-02", "S-20", "S-22", "S-25"], str(d2p))
check("s5: D4 partial = S-01,S-02,S-21,S-22,S-25", d4p == ["S-01", "S-02", "S-21", "S-22", "S-25"], str(d4p))
check("s5: D5 no = S-01,S-02,S-22", d5n == ["S-01", "S-02", "S-22"], str(d5n))
check("s5: D3 T2 = S-08,S-26,S-28", t2 == ["S-08", "S-26", "S-28"], str(t2))
check("s5: D3 T3 = S-10,S-20", t3 == ["S-10", "S-20"], str(t3))
check("s5: every row carries assessor, basis, location, verification status",
      all(r["assessor"].strip() and r["rating_basis"].strip() and r["evidence_location"].strip()
          and r["verification_status"].strip() for r in s5))
check("s5: no 'p.?' placeholders", all("p.?" not in r["evidence_location"] for r in s5))
check("s5: no sign-off 'pending' remains", all("pending" not in r["verification_status"].lower() for r in s5))
aj = json.load(open(AUDIT / "S5_aggregates_vFinal.json"))
check("s5: aggregates json reconciles with CSV rows",
      aj["n_judgements"] == 140 and aj["aggregates"]["D2"]["Partial"] == 5 and aj["aggregates"]["D5"]["Yes"] == 11)
check("s5: codebook CSV present", (SUP / "S5_codebook.csv").is_file())
check("s5: codebook markdown present", (SUP / "S5_codebook.md").is_file())
check("s5: typeset table source present", (SUP / "S5_Table_quality_appraisal.tex").is_file())
check("s5: codebook errata fixed (Table 3, D3/T2)",
      "Table 3" in (SUP / "S5_codebook.md").read_text() and "D3/T2: S-08" in (SUP / "S5_codebook.md").read_text())

# ---------- 6. automation re-scan + keyword artifacts ----------
kr = rows(AUDIT / "keyword_rescan_excluded_titles.csv")
check("rescan: keyword artifact present, 45 loose hits", len(kr) == 45, f"({len(kr)})")
rs = rows(AUDIT / "automation_rescan_final.csv")
check("rescan: final broadened re-scan present", len(rs) == 545, f"({len(rs)})")
n_pass = sum(1 for r in rs if r["reviewer_disposition_after_rescan"].startswith("PASS-TA"))
check("rescan: 2 PASS-TA records", n_pass == 2, f"({n_pass})")
check("rescan: report present", (AUDIT / "stage_a_reconstruction_report.md").is_file())
upd = DATA / "raw_search_exports" / "UPDATE_2026-12-20"
n_payloads = len(list(upd.glob("*"))) if upd.is_dir() else 0
check("update-search: dated payloads present", n_payloads >= 8, f"({n_payloads} files)")

# ---------- 7. separate figure files and caption order ----------
FIGURES = PROJECT / "figures"
for name in ["fig1_prisma_flow", "fig2_taxonomy", "fig3_operating_principle", "fig4_by_year"]:
    check(f"figures: {name} PDF exists", (FIGURES / "final" / f"{name}.pdf").is_file())
check("figures: maturity PNG exists", (FIGURES / "final" / "fig5_maturity.png").is_file())
for i in range(1, 6):
    check(f"figures: Fig{i}.tif export exists", (FIGURES / "final" / f"Fig{i}.tif").is_file())
check("figures: manuscript contains five caption blocks", len(re.findall(r"\\begin\{figure\}", tex)) == 5)
if mode == "submission":
    variant = MAN.with_name("SAVGS_systematic_review_caption_only.tex")
    if variant.is_file():
        vtex = variant.read_text(encoding="utf-8")
        check("figures: caption-only variant sets \\previewfiguresfalse", "\\previewfiguresfalse" in vtex)
        check("figures: caption-only variant keeps five caption blocks", len(re.findall(r"\\begin\{figure\}", vtex)) == 5)
        vpdf = variant.with_suffix(".pdf")
        check("figures: caption-only PDF present", vpdf.is_file())
        if vpdf.is_file():
            raw = vpdf.read_bytes()
            check("figures: caption-only PDF contains no embedded artwork", b"/Subtype /Image" not in raw and b"/Subtype/Image" not in raw)
else:
    embeds = ("\\includegraphics" in tex) or ("\\input{../figures/" in tex)
    check(f"figures: manuscript embedding matches {mode} mode", embeds)
figure_labels = ["flow", "byyear", "maturity", "taxonomy", "schematic"]
label_positions = [tex.index(f"\\label{{{label}}}") for label in figure_labels]
check("figures: captions follow first-citation numbering", label_positions == sorted(label_positions))
first_citations = [tex.index(f"\\ref{{{label}}}") for label in figure_labels]
check("figures: every figure is cited before its legend", all(cite < caption for cite, caption in zip(first_citations, label_positions)))
check("figures: by-year data exists", (FIGURES / "data" / "fig4_by_year.csv").is_file())
fy = rows(FIGURES / "data" / "fig4_by_year.csv")
check("figures: by-year totals = 28", sum(int(r["total"]) for r in fy) == 28)
check("figures: by-year tiers 23/3/2",
      (sum(int(r["T1"]) for r in fy), sum(int(r["T2"]) for r in fy), sum(int(r["T3"]) for r in fy)) == (23, 3, 2))
prisma_txt = (FIGURES / "tikz" / "fig1_prisma_flow.tex").read_text()
for token in ["n$ = 6,470", "3,439", "3,031", "2,972", "n$ = 166", "n$ = 81", "n$ = 85", "n$ = 55", "n$ = 30", "n$ = 2", "n$ = 28"]:
    check(f"prisma tikz: contains {token}", token in prisma_txt)

# ---------- 8. manuscript count sanity ----------
for token in ["6,470", "3,435", "3,031", "2,868", "2,865", "2,972", "166", "81", "85", "30", "28 studies", "6,225", "245"]:
    check(f"manuscript: contains {token}", token in tex)
for bad in ["6,388", "3,416", "16 times larger", "The source reproduces", "December 2020"]:
    check(f"manuscript: no '{bad}'", bad not in tex)
check("manuscript: short title present", "Short title:" in tex)
check("manuscript: Pooria ORCID present", "0009-0000-8234-2730" in tex)
check("manuscript: competing interests section present", "Competing Interests" in tex)
check("manuscript: Eq 4 in operating-principle caption", "(Eq~4)" in tex)
check("manuscript: no Eq~5 in operating-principle caption", "Eq~5" not in tex.split("SAVGS operating principle")[1][:1600] if "SAVGS operating principle" in tex else True)
check("manuscript: SWiM volume 368 in bbl", "2020;368:l6890" in (PROJECT / "manuscript" / "SAVGS_systematic_review.bbl").read_text())
bib = (PROJECT / "manuscript" / "references.bib").read_text()
import re as _re
keys = _re.findall(r'@\w+\{([^,]+),', bib)
bbl = (PROJECT / "manuscript" / "SAVGS_systematic_review.bbl").read_text()
cited = _re.findall(r'bibitem\{([^}]+)\}', bbl)
check("bib: 52 entries, all cited", len(keys) == 52 and set(keys) == set(cited), f"({len(keys)} entries, {len(cited)} cited)")

print(f"\n== validate_counts_vFinal: {passed} passed, {failed} failed ==")
sys.exit(1 if failed else 0)
