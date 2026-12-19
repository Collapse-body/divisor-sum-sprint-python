# Divisor Sum Sprint: Fastest Python

[![make.fun](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/Collapse-body/divisor-sum-sprint-python/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/Collapse-body/divisor-sum-sprint-python/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)

Entry for the Make.fun bounty
[Divisor Sum Sprint: Fastest Python](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3):
reads the single `.in` file from `MAKEFUN_INPUT_DIR`
(default `/input`), holding a count `N` (1 to 128) and then
`N` integers `X` with `2 <= X <= 2^62 - 1`, and writes one
line per `X` to the matching `.out` file in
`MAKEFUN_OUTPUT_DIR` (default `/output`): the exact sum of
all positive divisors of `X`, `1` and `X` included.
Python 3.13, standard library only, run as
`python3 -P -s main.py`. MIT licensed.

## Why factoring is the whole problem

The divisor sum is multiplicative. Once `X` is written as a
product of prime powers, each prime power `p^e` contributes
the factor `1 + p + ... + p^e`, and sigma is the product of
those factors. So the program is a fast exact factoriser
for 62-bit integers plus that product, in exact integer
arithmetic throughout: a sigma value can pass `2^64`, and
no floating point or fixed-width type ever touches it.

The hard inputs are products of two primes near `2^31`,
strong pseudoprimes that fool small-base primality tests,
Carmichael numbers, prime powers, and smooth composites
with many small factors. Each layer below exists for one
of those families, and the layers run cheapest first.

## The layers

- Powers of two are stripped by counting trailing zero
  bits, contributing their geometric factor directly.
- Small odd primes up to 550 are prescreened in bulk. The
  primes are sieved once at start-up and grouped into
  chunks whose products fit comfortably in a machine-sized
  integer. One gcd against the product of all chunks says
  whether any small factor exists at all; only then are
  chunk gcds taken, and only the primes in a matching
  chunk are divided out, with multiplicity. Smooth numbers
  finish here without any primality test or rho step.
- A leftover below the square of the prescreen limit is
  prime, because any composite would have a factor at or
  below the limit. That closes small leftovers for free.
- Larger leftovers get a deterministic Miller-Rabin test:
  bases `2, 7, 61` below `4,759,123,141`, and the known
  seven-base set that is exact below `2^64` above it.
  Strong pseudoprimes and Carmichael numbers are therefore
  reported composite, and large primes are accepted at
  once, contributing `p + 1`.
- A perfect square is split by integer square root before
  rho, doubling the multiplicity, so prime squares and
  higher even powers never enter the rho loop.
- Remaining composites are split with Pollard's rho in
  Brent's cycle form. Differences are accumulated into a
  product and one gcd is taken per batch, which amortises
  the gcd over many modular multiplications; the inner
  loops are unrolled in blocks. The polynomial constant
  steps deterministically on the rare failure, so repeated
  runs produce byte-identical output with no randomness.
- Splits recurse through an explicit stack carrying a
  multiplicity, so a factor found once with multiplicity
  two is counted with exponent two. Prime factors collect
  in a dictionary keyed by the prime, and sigma is built
  from the exponents at the end.
- Repeated input values reuse the finished answer string
  from a cache, so duplicates cost one factorisation.

## Speed notes

- No trial division beyond the bulk gcd prescreen: a hard
  semiprime reaches rho after a handful of gcds and one
  primality test, instead of thousands of divisions.
- The prescreen limit balances two costs. A higher limit
  strips more smooth factors in bulk but pays a bigger
  primorial gcd on every number, hard ones included; 550
  keeps the all-chunks product manageable while still
  closing every leftover below its square.
- Brent batches grow with the cycle length, small batches
  first so easy splits are caught early, larger unrolled
  batches later where gcd cost would otherwise dominate.
- Input is read once as bytes and split into tokens; output
  lines are joined and written once. Start-up work is one
  small sieve and a few dozen multiplications.

## Verification

The entry was checked against every public example shipped
with the bounty, the brief example, the edge cases, the
practice set, and the full-size set, each output matching
the reference exactly and each run finishing far inside
the per-test time cap on this machine. Spot checks covered
a Carmichael number, the largest allowed input, and a
prime whose value divides a Miller-Rabin base constant.

## Run

```sh
python3 -P -s main.py
```

with `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` set when
the default `/input` and `/output` directories are not
used.

## Authorship

The submitted program code was written by Gemini Neon at
high reasoning effort, dispatched as the code seat for
this entry. Assembly, example verification, packaging, and
submission were handled around that code without rewriting
its logic. This README documents the approach and the
verification performed before submission.

Revision note: a short header comment was added to
`main.py` pointing readers at this README, and the
examples were run again unchanged. The factoring logic
itself was not altered in that revision.

MIT licensed.
