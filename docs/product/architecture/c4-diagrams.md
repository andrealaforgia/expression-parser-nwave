# C4 Diagrams — expression-parser

Referenced from `docs/product/architecture/brief.md` (`## Application Architecture`).

## L1 — System Context

The deliverable is a library, not a deployed system. Context = the host application that embeds it.

```mermaid
C4Context
  title System Context — expression_parser library
  Person(endUser, "End User", "Types arithmetic formulas as text into the host application")
  Person(appDev, "Application Developer", "Embeds the library; maps typed errors to user-facing messages")
  System(hostApp, "Host Application", "Spreadsheet-like tool / pricing engine / report builder")
  System(exprLib, "expression_parser", "Pure, stateless Python library: parse / evaluate / calculate")
  Rel(endUser, hostApp, "Enters formula text into")
  Rel(appDev, exprLib, "Integrates and extends via")
  Rel(hostApp, exprLib, "Calls calculate(source) / parse+evaluate on")
  Rel(exprLib, hostApp, "Returns finite float or raises typed ExpressionError to")
```

## L2 — Container

Single container: the library runs in-process inside the host application. No data stores, no network, no I/O.

```mermaid
C4Container
  title Container Diagram — expression_parser inside host process
  Person(endUser, "End User")
  System_Boundary(host, "Host Application Process") {
    Container(hostCode, "Host Application Code", "any", "Collects formula strings, displays results/errors")
    Container(exprLib, "expression_parser", "Python >=3.12, zero runtime deps", "Validates and evaluates arithmetic expressions deterministically")
  }
  Rel(endUser, hostCode, "Submits formula text to")
  Rel(hostCode, exprLib, "Invokes parse / evaluate / calculate on")
  Rel(exprLib, hostCode, "Returns float or raises ExpressionSyntaxError / DivisionByZeroError / DomainError / ExpressionOverflowError to")
```

## L3 — Component (pipeline internals)

Included because the internal pipeline is the load-bearing structure ATs and slices bind to.

```mermaid
C4Component
  title Component Diagram — expression_parser package
  Container_Boundary(pkg, "expression_parser") {
    Component(api, "api / __init__", "api.py, __init__.py", "Public facade: parse, evaluate, calculate, to_source; re-exports error classes")
    Component(lexer, "Lexer", "lexer.py", "tokenize(source) -> list[Token]; positions; rejects unknown chars/names")
    Component(parser, "Parser", "parser.py", "parse(source) -> Expression; recursive descent per SPEC EBNF; depth guard")
    Component(evaluator, "Evaluator", "evaluator.py", "evaluate(expr) -> float; post-order match; isfinite check per step")
    Component(printer, "Printer", "printer.py", "to_source(expr) -> str; canonical form for round-trip property")
    Component(registry, "Function Registry", "functions.py", "FUNCTIONS: name -> FunctionSpec(impl, domain_check); single extension point")
    Component(astn, "AST Nodes", "ast_nodes.py", "Frozen dataclasses: NumberLiteral, BinaryOp, UnaryNegation, FunctionCall")
    Component(tokens, "Tokens", "tokens.py", "Frozen Token + TokenType with 0-based position")
    Component(errors, "Errors", "errors.py", "ExpressionError base + 4 typed subclasses")
  }
  Rel(api, parser, "Delegates parse/calculate to")
  Rel(api, evaluator, "Delegates evaluate/calculate to")
  Rel(parser, lexer, "Obtains token stream from")
  Rel(parser, astn, "Constructs immutable nodes from")
  Rel(lexer, registry, "Validates function names against")
  Rel(lexer, tokens, "Emits positioned tokens from")
  Rel(evaluator, registry, "Looks up impl + domain_check in")
  Rel(evaluator, astn, "Pattern-matches node types from")
  Rel(printer, astn, "Renders source text from")
  Rel(lexer, errors, "Raises ExpressionSyntaxError from")
  Rel(parser, errors, "Raises ExpressionSyntaxError from")
  Rel(evaluator, errors, "Raises evaluation errors from")
```

Dependency direction is strictly inward/downward: `api -> {parser, evaluator, printer} -> {lexer, ast_nodes, functions} -> {tokens, errors}`. No cycles; enforced by import-linter (ADR-001).
