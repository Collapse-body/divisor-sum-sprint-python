# Divisor sum sprint: sigma(X) for up to 128 integers below 2^62.
# Reads the single .in file, writes the matching .out file.
# Primorial prescreen, deterministic Miller-Rabin, Pollard-Brent.
import os
from math import gcd, isqrt

_MR_BASES_32 = (2, 7, 61)
_MR_BASES_64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _build_primorials():
    limit = 550
    sieve = bytearray(b"\x01") * (limit + 1)
    for i in range(3, 24, 2):
        if sieve[i]:
            step = i << 1
            sieve[i * i :: step] = b"\x00" * ((limit - i * i) // step + 1)
    chunks = []
    chunk_primes = []
    chunk_prod = 1
    p_all = 1
    max_chunk = 1 << 60
    for p in range(3, limit + 1, 2):
        if sieve[p]:
            if chunk_prod * p > max_chunk:
                chunks.append((chunk_prod, tuple(chunk_primes)))
                p_all *= chunk_prod
                chunk_primes = [p]
                chunk_prod = p
            else:
                chunk_primes.append(p)
                chunk_prod *= p
    if chunk_primes:
        chunks.append((chunk_prod, tuple(chunk_primes)))
        p_all *= chunk_prod
    return p_all, tuple(chunks), limit * limit


_P_ALL, _CHUNKS, _LIMIT_SQ = _build_primorials()


def is_prime(n: int) -> bool:
    n1 = n - 1
    s = (n1 & -n1).bit_length() - 1
    d = n1 >> s
    bases = _MR_BASES_32 if n < 4759123141 else _MR_BASES_64
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n1:
                break
            if x == 1:
                return False
        else:
            return False
    return True


def pollard_brent(n: int, _gcd=gcd) -> int:
    c = 1
    while True:
        y = c + 1
        r = 1
        g = 1
        while g == 1:
            x = y
            if r >= 8:
                for _ in range(r >> 3):
                    y = (y * y + c) % n
                    y = (y * y + c) % n
                    y = (y * y + c) % n
                    y = (y * y + c) % n
                    y = (y * y + c) % n
                    y = (y * y + c) % n
                    y = (y * y + c) % n
                    y = (y * y + c) % n
            else:
                for _ in range(r):
                    y = (y * y + c) % n
            if r < 128:
                ys = y
                q = 1
                for _ in range(r):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = _gcd(q, n)
            else:
                for _ in range(r >> 7):
                    ys = y
                    q = 1
                    for _ in range(32):
                        y = (y * y + c) % n
                        p0 = x - y
                        y = (y * y + c) % n
                        p0 *= x - y
                        y = (y * y + c) % n
                        p1 = x - y
                        y = (y * y + c) % n
                        p1 *= x - y
                        q = q * (p0 * p1) % n
                    g = _gcd(q, n)
                    if g > 1:
                        break
            r <<= 1
        if g == n:
            while True:
                ys = (ys * ys + c) % n
                g = _gcd(x - ys, n)
                if g > 1:
                    break
        if g < n:
            return g
        c += 1


def sigma(
    n: int,
    _gcd=gcd,
    _isqrt=isqrt,
    _p_all=_P_ALL,
    _chunks=_CHUNKS,
    _limit_sq=_LIMIT_SQ,
) -> int:
    tz = (n & -n).bit_length() - 1
    if tz:
        n >>= tz
        sig = (1 << (tz + 1)) - 1
        if n == 1:
            return sig
    else:
        sig = 1

    g = _gcd(n, _p_all)
    if g > 1:
        for chunk_prod, chunk_primes in _chunks:
            cg = _gcd(g, chunk_prod)
            if cg > 1:
                g //= cg
                for p in chunk_primes:
                    if cg % p == 0:
                        cg //= p
                        n //= p
                        s = p + 1
                        while n % p == 0:
                            n //= p
                            s = s * p + 1
                        sig *= s
                        if cg == 1:
                            break
                if g == 1:
                    break
        if n == 1:
            return sig

    if n < _limit_sq or is_prime(n):
        return sig * (n + 1)

    factors = {}
    r = _isqrt(n)
    if r * r == n:
        stack = [(r, 2)]
    else:
        d = pollard_brent(n)
        stack = [(d, 1), (n // d, 1)]

    while stack:
        m, mult = stack.pop()
        if m < _limit_sq or is_prime(m):
            factors[m] = factors.get(m, 0) + mult
            continue
        r = _isqrt(m)
        if r * r == m:
            stack.append((r, mult << 1))
            continue
        d = pollard_brent(m)
        stack.append((d, mult))
        stack.append((m // d, mult))

    for p, e in factors.items():
        if e == 1:
            sig *= p + 1
        else:
            s = p + 1
            for _ in range(e - 1):
                s = s * p + 1
            sig *= s

    return sig


def main() -> None:
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    in_names = sorted(
        e.name
        for e in os.scandir(in_dir)
        if e.name.endswith(".in") and e.is_file()
    )
    if len(in_names) != 1:
        raise RuntimeError(f"Expected 1 .in file in {in_dir}, found {len(in_names)}")

    in_name = in_names[0]
    in_path = os.path.join(in_dir, in_name)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, in_name[:-3] + ".out")

    with open(in_path, "rb") as f:
        tokens = f.read().split()

    if not tokens:
        with open(out_path, "wb") as f:
            f.write(b"")
        return

    count = int(tokens[0])
    cache = {}
    out_lines = []
    for i in range(1, count + 1):
        x = int(tokens[i])
        res = cache.get(x)
        if res is None:
            res = str(sigma(x))
            cache[x] = res
        out_lines.append(res)

    out_bytes = ("\n".join(out_lines) + "\n").encode("ascii") if out_lines else b""
    with open(out_path, "wb") as f:
        f.write(out_bytes)


if __name__ == "__main__":
    main()
