# ATDD Infrastructure Policy

Per `nw-distill-port-treatment-policy`. One file per project. Apply-if-exists;
write-if-absent; rewrite with `--policy=fresh`. Git history is the audit trail.
Bootstrapped at first DISTILL (feature: expression-parser, 2026-07-05).

## Driving
| Port | Mechanism | Note |
|---|---|---|
| `expression_parser` public API (`calculate`, `parse`, `evaluate`, `to_source`) | in-process function call from pytest-bdd steps | pure library, no CLI/HTTP; WS subprocess-e2e exempt (case 1: pure library, no entry point beyond import) |

## Driven internal (real)
| Port | Mechanism | Note |
|---|---|---|
| — none — | | D9: zero driven ports (no I/O, clock, randomness, filesystem) |

## Driven external / non-deterministic (fake)
| Port | Fake | Note |
|---|---|---|
| — none — | | pure, stateless, deterministic by contract (SPEC 5.2) |

State-delta port (`tests/common/state_delta.*`): NOT bootstrapped — no
state-mutating step exists (all components pure-function, D11); Mandate 8
degenerates to plain result/error assertions at the port boundary.
