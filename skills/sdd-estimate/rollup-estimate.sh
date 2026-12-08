#!/usr/bin/env bash
# rollup-estimate.sh — deterministic week totals for an /sdd-estimate file.
#
# Reads the "## Capacity" and "## Work items" tables of an estimate and prints
# the Markdown table that belongs under "## Calculation". Read-only: it never
# writes the estimate. The formulas are documented in
# references/estimation-method.md ("How the totals are computed").
#
# Usage:   rollup-estimate.sh <path/to/estimate.md> [--without W3,W7]
#          --without computes the totals of a smaller scope, leaving out items.
# Output:  the totals table on stdout; "note:", "warning:" and "error:" lines
#          on stderr.
# Exit:    0 ok (warnings allowed), 1 the tables are invalid, 2 bad usage.

set -euo pipefail
export LC_ALL=C

usage() { echo "usage: rollup-estimate.sh <path/to/estimate.md> [--without W3,W7]" >&2; exit 2; }
file="${1:-}"
without=""
[ -n "$file" ] && [ -f "$file" ] || usage
if [ $# -gt 1 ]; then
  [ $# -eq 3 ] && [ "$2" = "--without" ] && [ -n "$3" ] || usage
  without="$3"
fi

awk -v without="$without" '
  BEGIN {
    nskip = split(without, s, ",")
    for (i = 1; i <= nskip; i++) { gsub(/[[:space:]]/, "", s[i]); SKIP[s[i]] = 1 }
  }
  function trim(s) { gsub(/^[[:space:]]+|[[:space:]]+$/, "", s); return s }
  function isnum(s) { return s ~ /^[0-9]+(\.[0-9]+)?$/ }
  function bad(msg) { print "error: " msg > "/dev/stderr"; failed = 1 }
  function warn(msg) { print "warning: " msg > "/dev/stderr" }
  # Add one item (best, likely, worst) to the running totals of a group.
  function add(k, b, l, w,   m) {
    m = 0.3 * b + 0.4 * l + 0.3 * w
    M[k] += m
    LO[k] += m - b; LO2[k] += (m - b) ^ 2
    HI[k] += w - m; HI2[k] += (w - m) ^ 2
    if (b > MAXB[k]) MAXB[k] = b
    if (m > MAXM[k]) MAXM[k] = m
    if (w > MAXW[k]) MAXW[k] = w
  }
  # Half-correlated spread: between "all misses cancel out" and "all add up".
  function low(k)  { return M[k] - sqrt(0.5 * LO2[k] + 0.5 * LO[k] ^ 2) }
  function high(k) { return M[k] + sqrt(0.5 * HI2[k] + 0.5 * HI[k] ^ 2) }
  function max(a, b) { return a > b ? a : b }
  # Round up to the next half week; finer steps would be false precision.
  function half(x,   n) { n = int(x * 2); if (x * 2 - n > 1e-6) n++; return n / 2 }
  function weeks(a, b, c) { return sprintf("%.1f / %.1f / %.1f", half(a), half(b), half(c)) }

  { sub(/\r$/, "") }
  /^##[[:space:]]/ { section = tolower(trim(substr($0, 3))); row = 0; next }
  section != "capacity" && section != "work items" { next }
  !/^[[:space:]]*\|/ { next }
  {
    line = $0
    gsub(/\\\|/, "/", line)
    n = split(line, c, "|")
    for (i = 1; i <= n; i++) c[i] = trim(c[i])
    row++
    if (row == 1) {
      got = ""
      for (i = 2; i < n; i++) got = got (i > 2 ? "|" : "") tolower(c[i])
      want = section == "capacity" ? "platform|developers|days per week" : \
        "id|platform|work item|covers|best|likely|worst|confidence|unblocks others"
      if (got != want) { bad("## " section " header must be: " want); section = "" }
      next
    }
    if (c[2] ~ /^:?-+:?$/) next
  }
  section == "capacity" {
    p = tolower(c[2])
    if (n != 5) { bad("capacity row \"" p "\": expected 3 cells"); next }
    if (p in DEVS) bad("capacity row \"" p "\": listed twice")
    if (!isnum(c[3]) || c[3] + 0 <= 0) { bad("capacity row \"" p "\": Developers must be a number above 0"); next }
    if (!isnum(c[4]) || c[4] + 0 <= 0 || c[4] + 0 > 5) { bad("capacity row \"" p "\": Days per week must be above 0 and at most 5"); next }
    DEVS[p] = c[3] + 0; DPW[p] = c[4] + 0
    next
  }
  {
    id = c[2]
    if (n != 11) { bad(id ": expected 9 cells"); next }
    if (id in SEEN) bad(id ": ID used twice")
    SEEN[id] = 1
    if (!isnum(c[6]) || !isnum(c[7]) || !isnum(c[8])) { bad(id ": Best, Likely and Worst must be plain numbers (days)"); next }
    b = c[6] + 0; l = c[7] + 0; w = c[8] + 0; conf = tolower(c[9]); un = tolower(c[10])
    if (l <= 0 || b > l || l > w) bad(id ": needs Best <= Likely <= Worst and Likely above 0")
    if (conf !~ /^(high|medium|low)$/) bad(id ": Confidence must be high, medium or low")
    if (un !~ /^(yes|no)$/) bad(id ": Unblocks others must be yes or no")
    if (conf == "low" && w < 2 * l) bad(id ": low confidence needs Worst of at least 2 x Likely")
    if (conf == "medium" && w < 1.5 * l) bad(id ": medium confidence needs Worst of at least 1.5 x Likely")
    if (l > 5) warn(id ": Likely is over 5 days; split it into smaller items")
    if (id in SKIP) next
    items++
    C[items] = conf; P[items] = tolower(c[3]); B[items] = b; L[items] = l; W[items] = w; U[items] = un
  }
  END {
    for (id in SKIP) if (!(id in SEEN)) bad("--without " id ": no such item")
    if (!items && !failed) bad("no rows found under ## Work items")
    for (i = 1; i <= items; i++) {
      p = P[i]
      if (!(p in DEVS)) { if (!(p in MISSING)) bad("no ## Capacity row for platform \"" p "\""); MISSING[p] = 1; continue }
      if (!(p in USED)) { USED[p] = 1; order[++np] = p }
      add("d:" p, B[i], L[i], W[i])
      add("d:all", B[i], L[i], W[i])
      add("w:" p, B[i] / DPW[p], L[i] / DPW[p], W[i] / DPW[p])
      add("w:all", B[i] / DPW[p], L[i] / DPW[p], W[i] / DPW[p])
      if (C[i] == "low") lowdays += 0.3 * B[i] + 0.4 * L[i] + 0.3 * W[i]
      if (U[i] == "yes") { LEADS[p] = 1; add("lead:" p, B[i] / DPW[p], L[i] / DPW[p], W[i] / DPW[p]) }
    }
    if (failed) exit 1
    printf "note: low-confidence items are %.0f%% of the expected days\n", 100 * lowdays / M["d:all"] > "/dev/stderr"

    print "| Platform | Focused days (low / expected / high) | Person-weeks (low / expected / high) | Developers | Calendar weeks (low / expected / high) |"
    print "| --- | --- | --- | --- | --- |"
    for (i = 1; i <= np; i++) {
      p = order[i]; k = "w:" p
      # More developers shorten the work, but never below its longest item.
      CL[p] = max(low(k) / DEVS[p], MAXB[k])
      CM[p] = max(M[k] / DEVS[p], MAXM[k])
      CH[p] = max(high(k) / DEVS[p], MAXW[k])
      if (p in LEADS) {
        k2 = "lead:" p
        XL[p] = max(low(k2) / DEVS[p], MAXB[k2])
        XM[p] = max(M[k2] / DEVS[p], MAXM[k2])
        XH[p] = max(high(k2) / DEVS[p], MAXW[k2])
      }
      printf "| %s | %.1f / %.1f / %.1f | %s | %s | %s |\n", p, \
        low("d:" p), M["d:" p], high("d:" p), weeks(low(k), M[k], high(k)), DEVS[p], weeks(CL[p], CM[p], CH[p])
    }
    if (np < 2) exit 0
    # Elapsed: platforms run in parallel, each waiting for the slowest set of
    # "Unblocks others" items on any other platform.
    for (i = 1; i <= np; i++) {
      p = order[i]; wl = wm = wh = 0
      for (j = 1; j <= np; j++) {
        q = order[j]
        if (q != p && (q in LEADS)) { wl = max(wl, XL[q]); wm = max(wm, XM[q]); wh = max(wh, XH[q]) }
      }
      el = max(el, wl + CL[p]); em = max(em, wm + CM[p]); eh = max(eh, wh + CH[p])
    }
    printf "| **all, start to finish** | %.1f / %.1f / %.1f | %s | - | %s |\n", \
      low("d:all"), M["d:all"], high("d:all"), weeks(low("w:all"), M["w:all"], high("w:all")), weeks(el, em, eh)
  }
' "$file"
