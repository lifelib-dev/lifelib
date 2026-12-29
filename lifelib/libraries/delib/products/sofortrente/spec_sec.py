# mx2cy's spec for Sofort_DE_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (DELIB-SEC-PLAN.md §4).  A compiled cache raises IndexError for an
# argument outside [0, size), so each size covers the largest argument any cell is called
# with on a point the contract allows, in its frame and in the month after it,
# t = proj_len(), which the roll-forward reads and C4's full sweep evaluates every monthly
# cell at; plus one because the index starts at 0; and one of headroom.  mx2cy keys a size
# by a cell's parameter names, so every cell taking t alone shares one.  The contract is
# two References: Projection.proj_len refuses a life that begins at omega_age, 121, or
# later, and an Aufschubzeit and a guarantee that run past 12 omega_age months; and Data
# refuses a point issued more than future_horizon_mth, 120 months, after the valuation
# date.  So no point a report projects outruns these sizes, and a change to either needs
# them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is that of a life insured from
# birth, issued 120 months on: 12 * 121 + 120 = 1572 months, t = 0 .. 1571, and 1572 in the
# month after: 1573, and one of headroom, 1574.  A longer future_horizon_mth needs
# 12 * 121 + the horizon + 2.
# life, timing and kind, beside t: a life is 1 or 2; BEF_NB = 0, BEF_DECR = 1; ANNUITANT =
# 0, SURVIVOR = 1, GUARANTEE = 2, REFUND = 3, ALL = 4.  gcc names a 2-D cache's type by its
# outer length alone, so the three share the widest inner one, the five kinds': (1574, 5).
# k, policy months from Vertragsbeginn: 0 .. 1451 in the longest frame, and 1452 in the
# month after, which the tariff's deaths read: 1453, and one of headroom, 1454.
# life: 0 .. 2, alone and beside k and y.
# y, completed policy years: 0 .. 120, and 121 in the month after the longest frame: 122.
# x, an attained age: an annuitant of 120 beside a second life insured from birth reaches
# 120 + 120 = 240, whose rate is read at the table's last age: 241, and one of headroom,
# 242.
# table_sex, basis and life, beside x: M = 0, F = 1, U = 2; FIRST = 0, SECOND = 1; 0 .. 2.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1574, ("t", "life"): (1574, 5), ("t", "timing"): (1574, 5),
    ("t", "kind"): (1574, 5),
    "k": 1454, ("k", "life"): (1454, 3), "life": 3, ("y", "life"): (122, 3),
    ("x", "basis"): (242, 2), ("x", "table_sex", "basis"): (242, 3, 2),
    ("x", "table_sex", "life", "basis"): (242, 3, 3, 2)}}}}
