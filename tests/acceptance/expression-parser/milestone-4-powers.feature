@feature-expression-parser @acceptance
Feature: Powers behave predictably (slice-04)
  A developer raises numbers to powers and gets the mathematical convention:
  power binds tightest and is worked right to left, a leading minus applies
  after the power, a negative exponent gives the reciprocal, zero to the
  zero is one — and any result too large to represent, or a mathematically
  undefined power, is refused with a typed error instead of infinity.

  @slice-04 @covers-R41 @covers-R5 @contract-shape:pure-function
  Scenario: A tower of powers is worked right to left
    When the developer calculates the formula "2 ^ 3 ^ 2"
    Then the result is exactly 512.0

  @slice-04 @covers-R5 @contract-shape:pure-function
  Scenario: The power is done before the multiplication
    When the developer calculates the formula "2 * 3 ^ 2"
    Then the result is exactly 18.0

  @slice-04 @covers-R39 @covers-R11 @contract-shape:pure-function
  Scenario: A leading minus applies after the power
    When the developer calculates the formula "-2 ^ 2"
    Then the result is exactly -4.0

  @slice-04 @covers-R11 @contract-shape:pure-function
  Scenario: Bracketing the minus makes it part of the base
    When the developer calculates the formula "(-2) ^ 2"
    Then the result is exactly 4.0

  @slice-04 @covers-R40 @covers-R11 @contract-shape:pure-function
  Scenario: A negative exponent gives the reciprocal
    When the developer calculates the formula "2 ^ -3"
    Then the result is exactly 0.125

  @slice-04 @covers-R35 @contract-shape:pure-function
  Scenario: Zero to the power of zero is one
    When the developer calculates the formula "0 ^ 0"
    Then the result is exactly 1.0

  @slice-04 @error @covers-R34 @contract-shape:pure-function
  Scenario: A result too large to represent is refused
    When the developer calculates the formula "10 ^ 1000"
    Then the formula is rejected because the result is too large

  @slice-04 @error @covers-R34 @contract-shape:pure-function
  Scenario: An oversized result is refused even in the middle of a formula
    When the developer calculates the formula "10 ^ 1000 + 1"
    Then the formula is rejected because the result is too large

  @slice-04 @error @covers-R34 @contract-shape:pure-function
  Scenario: Zero raised to a negative power is mathematically undefined
    When the developer calculates the formula "0 ^ -1"
    Then the formula is rejected as mathematically undefined

  @slice-04 @error @covers-R29 @contract-shape:pure-function
  Scenario: A power missing its exponent is rejected where the exponent should be
    When the developer calculates the formula "2 ^"
    Then the formula is rejected as invalid at position 3
