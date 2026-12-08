import os

# --- Dancing Links (Algorithm X) over the 324-constraint Sudoku exact
# cover, FLAT ARRAYS, static matrix built once at import. ---
# Node 0 = root. Column headers 1..324. Data nodes 325..3240
# (729 rows x 4 nodes). Column of row r (cell=r//9, digit=r%9):
#   cell      -> r//9
#   row-digit -> 81  + (r//81)*9 + r%9
#   col-digit -> 162 + (r%9)*9   + r%9
#   box-digit -> 243 + box*9     + r%9
_NCOL = 324
_NNODE = 1 + _NCOL + 729 * 4  # 3241

_L = [0] * _NNODE
_R = [0] * _NNODE
_U = [0] * _NNODE
_D = [0] * _NNODE
_C = [0] * _NNODE
_S = [0] * (_NCOL + 1)
for _i in range(_NCOL + 1):
    _L[_i] = _i - 1 if _i > 0 else _NCOL
    _R[_i] = _i + 1 if _i < _NCOL else 0
    _U[_i] = _D[_i] = _i
_ROW_NODES = [None] * 729
for _r in range(729):
    _cell = _r // 9
    _d = _r % 9
    _box = (_cell // 27) * 3 + (_cell % 9) // 3
    _cols = (_cell, 81 + (_cell // 9) * 9 + _d,
             162 + (_cell % 9) * 9 + _d, 243 + _box * 9 + _d)
    _base = 325 + _r * 4
    for _k in range(4):
        _n = _base + _k
        _c = _cols[_k] + 1
        _C[_n] = _c
        # horizontal ring of the row
        _L[_n] = _base + _k - 1 if _k > 0 else _base + 3
        _R[_n] = _base + _k + 1 if _k < 3 else _base
        # vertical insert at bottom of column _c
        _U[_n] = _U[_c]
        _D[_n] = _c
        _D[_U[_c]] = _n
        _U[_c] = _n
        _S[_c] += 1
    _ROW_NODES[_r] = (_base, _base + 1, _base + 2, _base + 3)
del _i, _r, _cell, _d, _box, _cols, _base, _k, _n, _c
# Pristine copies: the matrix is mutated by every solve, and restoring
# it with slice assignment (C-speed pointer copies) is far cheaper than
# undoing ~324 uncover calls per puzzle. C[] never changes.
_L0 = _L[:]
_R0 = _R[:]
_U0 = _U[:]
_D0 = _D[:]
_S0 = _S[:]


def _cover(c, L=_L, R=_R, U=_U, D=_D, C=_C, S=_S):
    L[R[c]] = L[c]
    R[L[c]] = R[c]
    i = D[c]
    while i != c:
        j = R[i]
        while j != i:
            U[D[j]] = U[j]
            D[U[j]] = D[j]
            S[C[j]] -= 1
            j = R[j]
        i = D[i]


def _uncover(c, L=_L, R=_R, U=_U, D=_D, C=_C, S=_S):
    i = U[c]
    while i != c:
        j = L[i]
        while j != i:
            S[C[j]] += 1
            U[D[j]] = j
            D[U[j]] = j
            j = L[j]
        i = U[i]
    L[R[c]] = c
    R[L[c]] = c


def _search(sol, k, L=_L, R=_R, U=_U, D=_D, C=_C, S=_S):
    # cover/uncover inlined (hot path): a function call per cover cost
    # ~15% on top of the link work. Drain forced moves (s == 1)
    # iteratively in this frame; guess only on s > 1.
    k0 = k
    while True:
        if R[0] == 0:
            return True
        c = R[0]
        s = S[c]
        j = R[c]
        while j != 0:
            sj = S[j]
            if sj < s:
                s = sj
                c = j
                if s <= 1:
                    break
            j = R[j]
        if s == 0:
            for t in range(k - 1, k0 - 1, -1):
                r = sol[t]
                _j = L[r]
                while _j != r:
                    _cc = C[_j]
                    _i = U[_cc]
                    while _i != _cc:
                        _k = L[_i]
                        while _k != _i:
                            S[C[_k]] += 1
                            U[D[_k]] = _k
                            D[U[_k]] = _k
                            _k = L[_k]
                        _i = U[_i]
                    L[R[_cc]] = _cc
                    R[L[_cc]] = _cc
                    _j = L[_j]
                _cc = C[r]
                _i = U[_cc]
                while _i != _cc:
                    _k = L[_i]
                    while _k != _i:
                        S[C[_k]] += 1
                        U[D[_k]] = _k
                        D[U[_k]] = _k
                        _k = L[_k]
                    _i = U[_i]
                L[R[_cc]] = _cc
                R[L[_cc]] = _cc
            return False
        if s == 1:
            # inline cover(c)
            L[R[c]] = L[c]
            R[L[c]] = R[c]
            _i = D[c]
            while _i != c:
                _j = R[_i]
                while _j != _i:
                    U[D[_j]] = U[_j]
                    D[U[_j]] = D[_j]
                    S[C[_j]] -= 1
                    _j = R[_j]
                _i = D[_i]
            r = D[c]
            sol[k] = r
            _j = R[r]
            while _j != r:
                _cc = C[_j]
                L[R[_cc]] = L[_cc]
                R[L[_cc]] = R[_cc]
                _i = D[_cc]
                while _i != _cc:
                    _k = R[_i]
                    while _k != _i:
                        U[D[_k]] = U[_k]
                        D[U[_k]] = D[_k]
                        S[C[_k]] -= 1
                        _k = R[_k]
                    _i = D[_i]
                _j = R[_j]
            k += 1
            continue
        # guess on column c
        L[R[c]] = L[c]
        R[L[c]] = R[c]
        _i = D[c]
        while _i != c:
            _j = R[_i]
            while _j != _i:
                U[D[_j]] = U[_j]
                D[U[_j]] = D[_j]
                S[C[_j]] -= 1
                _j = R[_j]
            _i = D[_i]
        r = D[c]
        while r != c:
            sol[k] = r
            _j = R[r]
            while _j != r:
                _cc = C[_j]
                L[R[_cc]] = L[_cc]
                R[L[_cc]] = R[_cc]
                _i = D[_cc]
                while _i != _cc:
                    _k = R[_i]
                    while _k != _i:
                        U[D[_k]] = U[_k]
                        D[U[_k]] = D[_k]
                        S[C[_k]] -= 1
                        _k = R[_k]
                    _i = D[_i]
                _j = R[_j]
            if _search(sol, k + 1):
                return True
            _j = L[r]
            while _j != r:
                _cc = C[_j]
                _i = U[_cc]
                while _i != _cc:
                    _k = L[_i]
                    while _k != _i:
                        S[C[_k]] += 1
                        U[D[_k]] = _k
                        D[U[_k]] = _k
                        _k = L[_k]
                    _i = U[_i]
                L[R[_cc]] = _cc
                R[L[_cc]] = _cc
                _j = L[_j]
            r = D[r]
        # inline uncover(c)
        _i = U[c]
        while _i != c:
            _j = L[_i]
            while _j != _i:
                S[C[_j]] += 1
                U[D[_j]] = _j
                D[U[_j]] = _j
                _j = L[_j]
            _i = U[_i]
        L[R[c]] = c
        R[L[c]] = c
        for t in range(k - 1, k0 - 1, -1):
            r = sol[t]
            _j = L[r]
            while _j != r:
                _cc = C[_j]
                _i = U[_cc]
                while _i != _cc:
                    _k = L[_i]
                    while _k != _i:
                        S[C[_k]] += 1
                        U[D[_k]] = _k
                        D[U[_k]] = _k
                        _k = L[_k]
                    _i = U[_i]
                L[R[_cc]] = _cc
                R[L[_cc]] = _cc
                _j = L[_j]
            _cc = C[r]
            _i = U[_cc]
            while _i != _cc:
                _k = L[_i]
                while _k != _i:
                    S[C[_k]] += 1
                    U[D[_k]] = _k
                    D[U[_k]] = _k
                    _k = L[_k]
                _i = U[_i]
            L[R[_cc]] = _cc
            R[L[_cc]] = _cc
        return False


def _solve(puz, C=_C, L=_L, R=_R, U=_U, D=_D, S=_S,
           cover=_cover, uncover=_uncover):
    sol = [0] * 81
    nclue = 0
    for cell in range(81):
        ch = puz[cell]
        if ch != 46:
            r = cell * 9 + (ch - 49)
            for n in _ROW_NODES[r]:
                cover(C[n])
            sol[nclue] = _ROW_NODES[r][0]
            nclue += 1
    ok = _search(sol, nclue)
    # Restore the matrix wholesale (slice copies) instead of unwinding
    # ~324 uncover calls; the search already undid its own covers on
    # the failure path, so this is a pure reset either way.
    L[:] = _L0
    R[:] = _R0
    U[:] = _U0
    D[:] = _D0
    S[:] = _S0
    if not ok:
        return None
    grid = bytearray(81)
    for t in range(81):
        row = (sol[t] - 325) >> 2
        grid[row // 9] = 49 + row % 9
    return bytes(grid)


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(indir)[0]
    data = open(indir + "/" + name, "rb").read()
    lines = data.split(b"\n")
    t = int(lines[0])
    memo = {}
    out = []
    for k in range(t):
        puz = lines[1 + k]
        sol = memo.get(puz)
        if sol is None:
            if b"." not in puz:
                sol = puz
            else:
                sol = _solve(puz)
            memo[puz] = sol
        out.append(sol)
    open(outdir + "/" + name[:-3] + ".out", "wb").write(b"\n".join(out) + b"\n")


main()
