#!/usr/bin/env python3
"""Finite checks of single steps of PROOF.md (Problem 570).

They test the elementary lemmas and case analyses on small instances. They do not
prove Theorem 1, and they do not test the regularity step (Lemma 13) or the
statements "for large k". Four controls run a check with a deliberately false
statement and require that it fails.
"""
import itertools, math, random, signal, sys
from fractions import Fraction as Fr

TIME_LIMIT = 300


class CheckFailed(Exception):
    pass


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


def check(cond, msg):
    if not cond:
        raise CheckFailed(msg)


def on_alarm(signum, frame):
    fail("time limit of %d s" % TIME_LIMIT)


# ---------------------------------------------------------------- Lemma 3
def lemma3(hmax, with_exception=True):
    cases = exceptions = 0
    for h in range(4, hmax + 1):
        for r in range(2, h // 2 + 1):
            adj = [set(((i - 1) % h, (i + 1) % h)) for i in range(h)]
            adj[0].add(r)
            adj[r].add(0)
            pairs = [set() for _ in range(h)]  # pairs[l]: end pairs of paths of length l

            def dfs(start, v, seen, l):
                if l:
                    pairs[l].add((start, v))
                for w in adj[v]:
                    if not seen >> w & 1:
                        dfs(start, w, seen | 1 << w, l + 1)

            for s in range(h):
                dfs(s, s, 1 << s, 0)
            edges = [(i, w) for i in range(h) for w in adj[i]]
            for mask in range(1, 2 ** h - 1):
                proper = with_exception and all((mask >> a ^ mask >> b) & 1 for a, b in edges)
                for l in range(1, h):
                    found = any((mask >> a ^ mask >> b) & 1 for a, b in pairs[l])
                    exc = proper and l % 2 == 0
                    check(found != exc, "Lemma 3 at h=%d r=%d l=%d" % (h, r, l))
                    cases += 1
                    exceptions += exc
    print("Lemma 3: %d cases (h <= %d), %d of them the exception: ok" % (cases, hmax, exceptions))


# ---------------------------------------------------------------- Lemma 4
def largest_theta(n, adj):
    """largest number of vertices of a cycle with a chord (0 if none)"""
    best = 0
    for root in range(n):
        allowed = ((1 << n) - 1) >> root << root

        def dfs(v, seen, cnt, chords):
            nonlocal best
            # chords: some edge inside the path that is not a path edge
            if cnt >= 3 and adj[v] >> root & 1:
                if cnt > best and (chords or cyc_chord(seen, cnt)):
                    best = cnt
            nxt = adj[v] & allowed & ~seen
            while nxt:
                b = nxt & -nxt
                nxt ^= b
                dfs(b.bit_length() - 1, seen | b, cnt + 1, False)

        def cyc_chord(seen, cnt):
            e = sum(bin(adj[u] & seen).count("1") for u in range(n) if seen >> u & 1) // 2
            return e > cnt

        dfs(root, 1 << root, 1, False)
    return best


def lemma4(trials, rng, plus=1):
    hist = {}
    for _ in range(trials):
        n = rng.randint(5, 10)
        p = rng.uniform(0.35, 0.8)
        adj = [0] * n
        for a, b in itertools.combinations(range(n), 2):
            if rng.random() < p:
                adj[a] |= 1 << b
                adj[b] |= 1 << a
        s = 0
        while s < n:
            good = True
            for S in itertools.combinations(range(n), s + 1):
                mask = sum(1 << v for v in S)
                nb = 0
                for v in S:
                    nb |= adj[v]
                if bin(nb & ~mask).count("1") < 2 * (s + 1) + 1:
                    good = False
                    break
            if not good:
                break
            s += 1
        if s:
            check(largest_theta(n, adj) >= 3 * s + plus, "Lemma 4 at s=%d" % s)
            hist[s] = hist.get(s, 0) + 1
    check(hist.get(2, 0) >= 20, "Lemma 4: too few cases with s = 2")
    print("Lemma 4: random graphs on 5..10 vertices, number of cases by s:", dict(sorted(hist.items())), "ok")


# ---------------------------------------------------------------- Lemma 12 (b)
# A route is a list of blocks: ('in', piece, p, q) is a path inside a piece from p to q (empty if p == q),
# ('go', p, q) is a connecting path or edge. Vertices are pairs (piece, name).
def verify_route(route, u, w, link, inner, r, need):
    cur = u
    used = {}
    links = set()
    long_pieces = set()
    for b in route:
        if b[0] == 'in':
            _, i, p, q = b
            check(p == cur and p[0] == i and q[0] == i, "route: block does not start at the current vertex")
            used.setdefault(i, []).append((p, q))
            if p != q:
                long_pieces.add(i)
            cur = q
        else:
            _, p, q = b
            check(p == cur, "route: link does not start at the current vertex")
            key = frozenset((p, q))
            check(key in link and key not in links, "route: not a link, or a link used twice")
            links.add(key)
            cur = q
    check(cur == w, "route: wrong end")
    for i, segs in used.items():
        check(len(segs) <= 2, "route: more than two paths in a piece")
        ends = [set(s) for s in segs]
        if len(ends) == 2:
            check(not ends[0] & ends[1], "route: two paths in a piece share an end")
    # vertices touched by links but not covered by an inside path (inner vertices of ring paths)
    visited = [v for segs in used.values() for s in segs for v in set(s)]
    visited += [v for k in links for v in k if v in inner]
    if u in inner:
        visited.append(u)
    if w in inner:
        visited.append(w)
    cnt = {}
    for v in visited:
        cnt[v] = cnt.get(v, 0) + 1
    for v, c in cnt.items():
        if v in inner:
            check(c <= 2, "route: inner vertex used twice")
        else:
            check(c == 1, "route: vertex used twice")
    check(3 * len(long_pieces) >= need, "route: too few pieces with a path of variable length")


def ladder_routes(r):
    """pieces 1..r; names x, X (= x'), y, Y (= y'), and generic g, h"""
    V = []
    for i in range(1, r + 1):
        names = ['g', 'h'] + (['x', 'X'] if i > 1 else []) + (['y', 'Y'] if i < r else [])
        V += [(i, n) for n in names]
    link = set()
    for i in range(1, r):
        link.add(frozenset(((i, 'y'), (i + 1, 'x'))))
        link.add(frozenset(((i, 'Y'), (i + 1, 'X'))))
    other = {'x': 'X', 'X': 'x', 'y': 'Y', 'Y': 'y'}
    line = {'x': 'y', 'X': 'Y', 'y': 'x', 'Y': 'X'}
    n = 0
    for u in V:
        for w in V:
            if u == w:
                continue
            a, b, flip = u, w, False
            if a[0] > b[0]:
                a, b, flip = w, u, True
            i, j = a[0], b[0]
            left, mid, right = i - 1, j - i - 1, r - j

            def across(cur, frm, to, arrive_not=None):
                """from cur in piece frm to piece to along one line; arrive at a vertex != arrive_not"""
                d = 1 if to > frm else -1
                out, inn = ('y', 'x') if d == 1 else ('x', 'y')
                ln = out
                if arrive_not == (to, inn):
                    ln = other[out]
                R = []
                for t in range(frm, to, d):
                    R.append(('in', t, cur, (t, ln)))
                    q = (t + d, line[ln])
                    R.append(('go', (t, ln), q))
                    cur = q
                return R, cur

            def turn(j, start, end, d):
                """start in piece j, out to the end of the ladder in direction d and back to end in piece j"""
                out, inn = ('y', 'x') if d == 1 else ('x', 'y')
                last = r if d == 1 else 1
                o, bk = out, other[out]
                if end == (j, o) or start == (j, bk):
                    o, bk = bk, o
                R = [('in', j, start, (j, o))]
                t, cur = j, (j, o)
                while t != last:
                    q = (t + d, line[cur[1]])
                    R.append(('go', cur, q))
                    t += d
                    cur = q
                    if t != last:
                        R.append(('in', t, cur, (t, o)))
                        cur = (t, o)
                R.append(('in', last, cur, (last, line[bk])))
                cur = (last, line[bk])
                while t != j:
                    q = (t - d, bk)
                    R.append(('go', cur, q))
                    t -= d
                    cur = q
                    if t != j:
                        R.append(('in', t, cur, (t, line[bk])))
                        cur = (t, line[bk])
                R.append(('in', j, cur, end))
                return R

            m = max(left, mid, right)
            if m == right:
                R, cur = across(a, i, j, b) if i < j else ([], a)
                R = R + turn(j, cur, b, 1)
                s, e = a, b
            elif m == left:
                R, cur = across(b, j, i, a) if i < j else ([], b)
                R = R + turn(i, cur, a, -1)
                s, e = b, a
            else:
                R, cur = across(a, i, j)
                R = R + [('in', j, cur, b)]
                s, e = a, b
            verify_route(R, s, e, link, set(), r, r - 2)
            n += 1
    return n


def ring_routes(r, lens, longer_side=True):
    """pieces 0..r-1 with a, b and generic g, h; R_i from b_i to a_(i+1), inner vertex (i,'m') if length 2"""
    V = [(i, n) for i in range(r) for n in ('a', 'b', 'g', 'h')]
    inner = {(i, 'm') for i in range(r) if lens[i] == 2}
    link = set()
    for i in range(r):
        p, q = (i, 'b'), ((i + 1) % r, 'a')
        if lens[i] == 2:
            link.add(frozenset((p, (i, 'm'))))
            link.add(frozenset(((i, 'm'), q)))
        else:
            link.add(frozenset((p, q)))

    def forward(cur, w):
        """from cur forward around the ring until w is reached"""
        R = []
        first = True
        while True:
            i = cur[0]
            if cur[1] == 'm':
                q = ((i + 1) % r, 'a')
                R.append(('go', cur, q))
                cur = q
            else:
                if cur[0] == w[0] and w[1] != 'm' and not first:
                    R.append(('in', i, cur, w))
                    return R
                R.append(('in', i, cur, (i, 'b')))
                cur = (i, 'b')
                q = (i, 'm') if lens[i] == 2 else ((i + 1) % r, 'a')
                R.append(('go', cur, q))
                cur = q
            first = False
            if cur == w:
                if w[1] != 'm':
                    R.append(('in', w[0], w, w))
                return R

    def strictly_between(u, w):
        i, j = u[0], w[0]
        if i == j and w[1] == 'm':
            return 0
        c, t = 0, (i + 1) % r
        while t != j:
            c += 1
            t = (t + 1) % r
        return c + (1 if w[1] == 'm' else 0)

    n = 0
    allv = V + sorted(inner)
    for u in allv:
        for w in allv:
            if u == w:
                continue
            if u[0] == w[0] and u[1] != 'm' and w[1] != 'm':
                i = u[0]
                s, e = u, w
                if s == (i, 'b') or e == (i, 'a'):
                    s, e = e, s
                # s to a_i, backwards around the ring to b_i, then to e: reverse of e -> b_i -> ... -> a_i -> s
                R = [('in', i, e, (i, 'b'))]
                q = (i, 'm') if lens[i] == 2 else ((i + 1) % r, 'a')
                R.append(('go', (i, 'b'), q))
                tail = forward(q, (i, 'a')) if q != (i, 'a') else [('in', i, q, q)]
                last = tail.pop()
                check(last[0] == 'in' and last[1] == i, "ring: tail")
                R += tail + [('in', i, (i, 'a'), s)]
                verify_route(R, e, s, link, inner, r, r - 2)
            else:
                if not longer_side or strictly_between(u, w) >= strictly_between(w, u):
                    verify_route(forward(u, w), u, w, link, inner, r, r - 2)
                else:
                    verify_route(forward(w, u), w, u, link, inner, r, r - 2)
            n += 1
    return n


def lemma12():
    n = sum(ladder_routes(r) for r in range(5, 12))
    m = 0
    for r in range(3, 8):
        for lens in itertools.product((1, 2), repeat=r):
            m += ring_routes(r, lens)
    print("Lemma 12(b): routes for %d pairs in ladders (r = 5..11) and %d in rings (r = 3..7): ok" % (n, m))


# ---------------------------------------------------------------- packing in 8.5
def partitions(total, largest):
    if total == 0:
        yield ()
        return
    for p in range(min(total, largest), 0, -1):
        for rest in partitions(total - p, p):
            yield (p,) + rest


def packing(mmax, room=None):
    """room(m, k) is the number N of vertices; the proof has N >= 2m + (k-1)/2 and uses N >= 2m + 1"""
    n = 0
    for m in range(1, mmax + 1):
        for part in partitions(m, m):          # trees with p edges and p+1 vertices: the worst case
            sizes = [p + 1 for p in part]
            for k in (3, 5, 7, 11):
                N = room(m, k) if room else 2 * m + (k - 1) // 2
                states = {(P, N - P) for P in range(N + 1)}
                for c in sizes:
                    new = set()
                    for P, Q in states:
                        moved = False
                        if P >= c:
                            new.add((P - c, Q))
                            moved = True
                        if Q >= c:
                            new.add((P, Q - c))
                            moved = True
                        check(moved, "packing in 8.5 at m=%d k=%d %s" % (m, k, sizes))
                    states = new
                n += 1
    print("8.5 packing with N = %s: every order of choices succeeds, %d cases (m <= %d): ok"
          % ("2m + 1" if room else "2m + (k-1)/2", n, mmax))


# ---------------------------------------------------------------- separator in 8.4
def closure(trials, rng):
    for _ in range(trials):
        n = rng.randint(10, 300)
        edges = {(rng.randrange(v), v) for v in range(1, n)}
        tree = set(edges)
        for _ in range(rng.randint(0, n // 8)):
            a, b = sorted(rng.sample(range(n), 2))
            edges.add((a, b))
        extra = edges - tree
        cap = rng.randint(1, n)
        adj = [set() for _ in range(n)]
        for a, b in edges:
            adj[a].add(b)
            adj[b].add(a)
        parent = {b: a for a, b in tree}
        size = [1] * n
        cut = set()
        for v in range(n - 1, -1, -1):         # children have larger numbers
            if size[v] > cap:
                cut.add(v)
            elif v:
                size[parent[v]] += size[v]
        check(len(cut) * cap <= n, "separator of the tree")
        A0 = set(cut) | {x for e in extra for x in e}
        A = set(A0)
        while True:
            v = next((v for v in range(n) if v not in A and len(adj[v] & A) >= 2), None)
            if v is None:
                break
            A.add(v)
        check(len(A) <= 2 * len(A0) + len(extra), "closure bound")
        seen = set(A)
        for v in range(n):
            if v not in seen:
                comp, st = 0, [v]
                seen.add(v)
                while st:
                    x = st.pop()
                    comp += 1
                    for y in adj[x] - seen:
                        seen.add(y)
                        st.append(y)
                check(comp <= cap, "component size")
    print("8.4 separator: %d random near-trees: ok" % trials)


# ---------------------------------------------------------------- 8.2 packing
def packing82(rng, trials):
    """if a component does not fit then c_1+...+c_(j-1)+2c_j > (1-eta)(IX+IY+S)-8"""
    bad = 0
    for _ in range(trials):
        eta = Fr(1, rng.randint(5, 50))
        IX, IY, S = (rng.randint(0, 200) for _ in range(3))

        def fits(n1, n2):
            s1 = max(0, math.ceil(Fr(n1) / (1 - eta) - IX))
            s2 = max(0, math.ceil(Fr(n2) / (1 - eta) - IY))
            return s1 + s2 <= S

        n1 = n2 = 0
        c = rng.randint(3, 200)
        while c >= 3:
            a, b = fits(n1 + c, n2), fits(n1, n2 + c)
            if not a and not b:
                check(n1 + n2 + 2 * c > (1 - eta) * (IX + IY + S) - 8, "packing in 8.2")
                bad += 1
                break
            if a and (not b or rng.random() < .5):
                n1 += c
            else:
                n2 += c
            if rng.random() < .3:
                c = rng.randint(2, c)
    print("8.2 packing: %d random states without room: ok" % bad)


# ---------------------------------------------------------------- constants
def constants():
    for eps in (Fr(1), Fr(1, 2), Fr(1, 10), Fr(1, 1000), Fr(1, 10 ** 6), Fr(1, 10 ** 8)):
        eta = min(eps / 10, Fr(1, 10 ** 7))
        eta1 = lam = eta / 10
        om = lam * eta / 4
        C1 = 140 / eta1
        gam = om * eta1 / 140
        lam2 = eta * eta1 / 6
        om2 = lam2 * eta / 4
        eps3 = lam2 * om2 / 12
        zeta, tau = Fr(1, 10 ** 4), Fr(1, 10 ** 5)
        L = [
            (140 * gam / om <= eta1, "Z_3"),
            (140 / C1 <= eta1, "Z_2"),
            ((1 - 4 * eta1) >= 1 - eta, "after the deletions"),
            (Fr(3, 4) <= (1 - eta) * (1 - 6 * eta1), "room for H' in Lemma 2"),
            ((1 - eta1) ** 2 >= 1 - eta, "regime 1, odd k"),
            (6 * eps3 / om2 == lam2 / 2, "step 4a"),
            (eta / 3 * eta1 == 2 * lam2, "step 4a, U_0"),
            (4 * eps3 / eta <= eta1, "step 4b, D"),
            (1 - 8 * eta1 >= 1 - eta, "step 4b, rest"),
            ((1 + 2 * eta) / (1 + eps) <= 1 - 2 * eta, "step 4b, beginning"),
            (Fr(4, 3) * (1 + 2 * eta) <= 2, "step 4b, end"),
            ((1 + 2 * eta) / 2 < Fr(2, 3), "step 4b, middle"),
            ((1 - eta / 32) * (1 + eta / 4) > 1 + eta / 8, "Lemma 13, length"),
            (eta / 2 / (1 + eta) >= eta / 3, "size of I_W"),
            ((1 - eta) * (1 + 11 * eta) >= 1 + 9 * eta, "8.3"),
            (2 - 2 * eta - (1 + 11 * eta) >= 1 - 13 * eta, "8.3, I_Y"),
            (2 * (1 + 11 * eta) / (1 - eta) <= Fr(201, 100), "8.3, N"),
            (Fr(201, 100) * om <= eta, "8.3, omega N"),
            (27 * eta < zeta / 3, "8.4 (1)"),
            (2 * tau + eta < zeta / 3, "8.4 (2)"),
            (1 + 9 * eta - tau + 2 * eta < 1 - 13 * eta, "8.4 (3)"),
            (zeta / 2 * (1 - 13 * eta) >= zeta / 3, "8.4, X_g"),
            (Fr(99, 100) * (1 - 13 * eta) >= Fr(98, 100), "8.5, P_0"),
            (1 - Fr(1, 99) >= Fr(98, 100), "8.5, degrees"),
            (Fr(98, 100) ** 2 / (Fr(98, 100) + 2) >= Fr(3, 10), "8.5, independent set"),
            (Fr(201, 100) - 2 * Fr(98, 100) <= Fr(5, 100), "8.5, exceptional vertices"),
        ]
        for ok, name in L:
            check(ok, "constant: " + name + " eps=%s" % eps)
    print("constants: %d inequalities for 6 values of epsilon: ok" % len(L))


# ---------------------------------------------------------------- lower bound
def lower_bound():
    n = 0
    for k in range(4, 3001):
        lo = (k - 2) * (k - 3) // 2
        x = Fr((k - 2) ** 2 - (k - 1) // 2, 2)
        check(lo < x, "no failing m")
        for m in {lo, math.ceil(x) - 1}:
            check((k - 3) * (k - 1) + 1 > 2 * m + (k - 1) // 2, "lower bound")
            n += 1
        m = math.ceil(x)
        check((k - 2) ** 2 <= 2 * m + (k - 1) // 2, "threshold of the example")
    print("Corollary 2: lower bound arithmetic for 4 <= k <= 3000: ok")
    for k, t, R in ((5, 3, 9), (6, 3, 11), (6, 4, 16), (6, 5, 21)):   # values quoted in arXiv 2606.11174
        check((t - 1) * (k - 1) + 1 == R, "known value")
    print("(t-1)(k-1)+1 equals the four values R(C_k,K_t) quoted in arXiv 2606.11174: ok")


# ---------------------------------------------------------------- controls
def control(name, expected, run):
    """run() checks a false statement; it has to fail, and at the expected check"""
    try:
        run()
    except CheckFailed as e:
        check(str(e).startswith(expected), "control '%s' failed at another check: %s" % (name, e))
        print("control, has to fail: %s -> \"%s\": ok" % (name, e))
        return
    raise CheckFailed("control '%s' was not detected" % name)


def controls():
    control("Lemma 3 without its exception", "Lemma 3 at", lambda: lemma3(6, with_exception=False))
    control("Lemma 4 with 3s+3 instead of 3s+1", "Lemma 4 at", lambda: lemma4(6000, random.Random(4), plus=3))
    control("rings, always the same way round", "route: too few pieces", lambda: ring_routes(7, (1,) * 7, longer_side=False))
    control("8.5 packing with N = 2m", "packing in 8.5", lambda: packing(14, room=lambda m, k: 2 * m))


def run_all():
    rng = random.Random(570)
    lemma3(11)
    lemma4(6000, rng)
    lemma12()
    packing(14)
    packing(14, room=lambda m, k: 2 * m + 1)
    packing82(rng, 20000)
    closure(400, rng)
    constants()
    lower_bound()
    controls()


def main():
    signal.signal(signal.SIGALRM, on_alarm)
    signal.alarm(TIME_LIMIT)
    try:
        run_all()
    except CheckFailed as e:
        fail(e)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
