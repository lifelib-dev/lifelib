# mx2cy's spec for Medical_KR_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; KRLIB-SEC-PLAN.md 6.4, *C*).
# A compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the roll-forward reads and C4's full
# sweep evaluates every monthly cell at; plus one because the index starts at 0.  No size
# has headroom past that: each is held to its derivation by a test.  mx2cy keys a size by a
# cell's parameter names, so every cell taking t alone shares one, and every cell taking a
# policy year alone shares y's.  The contract is three References and one of Data's.
# Projection.proj_len refuses an issue age outside issue_age_min, 0, to issue_age_max, 65,
# a max_cover_age above max_cover_age_max, 100, and reentry_cycles and reentry_period that
# are not whole numbers, 1 or more; Data refuses a point issued more than
# future_horizon_mth, 120 months, after the valuation date.  So every frame from issue ends
# by age max_cover_age_max, and the longest cover from issue is
# 12 * (max_cover_age_max - issue_age_min) = 1,200 months, 100 years, a point issued at 0
# under re-entry cycles that run past 100 years, which the frame then ends at the age
# ceiling.  No point a report projects outruns these sizes; a change to one of the four
# References needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 1,200
# months, issued future_horizon_mth, 120 months, after the valuation date: 1,320 months,
# t = 0 .. 1,319, and 1,320 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(1320), reads the count carried into 1,321,
# pols_if_at(1321, BEF_NB): 1,322, which is
# 12 * (max_cover_age_max - issue_age_min) + future_horizon_mth + 2.  A longer
# future_horizon_mth needs t raised to 12 * 100 + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 5, the codes, 6.
# kind, beside t in claims: GE_IN = 0 to NP_THREE = 4 and ALL = 5, the codes, 6.  The two
# 2-D caches of t share one inner width, here both 6: Cython's unpickle code converts the
# 2-D caches of one outer size with one function, and two widths are refused by gcc 14 and
# would write past the narrower array (USLIB-SEC-PLAN.md 7.2, Record -- M15;
# UKLIB-SEC-PLAN.md 6.3, Record -- M8).
# y, a policy year, 1-based, in every cell of the year alone: the renewal ledger, the
# trends, the utilisation and the claims of a year, read at policy_year(t) in cover and by
# the ledger and the checks from entry_year() to the frame's last year, at most
# (1,200 - 1) // 12 + 1 = 100, a policy month of the longest cover; and a year's renewal
# reads the year before, never the year after: 101, which is
# max_cover_age_max - issue_age_min + 1.
# kind, beside y in claims_ann_pp: GE_IN = 0 to ALL = 5, the codes, 6; and b, beside y in
# band_share, a band, 1 to 5, numbered as the contract numbers them, 6.  The two 2-D caches
# of y share one inner width, 6.
# b, a band, alone in band_relativity: 2 to 5, the bands whose relativity is tabulated, 1
# solved and refused there: 6, the widths of band_share's bands.
# stream, a severity stream, alone in sev_mean: SEV_GE_IN = 0 to SEV_MRI = 7, the eight
# streams the model reads, which Data requires each on a line: 8.
#
# The utilisation, severity, claim-shape and 본인부담상한제 tables have no size here: no
# cell takes an age band, a point of a stream or a bucket.  Data holds each as arrays read
# element by element, the claim-shape table's buckets and a stream's points by position to
# their counts, whose extents are the tables' own.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1322, ("t", "timing"): (1322, 6), ("t", "kind"): (1322, 6),
    "y": 101, ("y", "kind"): (101, 6), ("y", "b"): (101, 6), "b": 6, "stream": 8}}}}
