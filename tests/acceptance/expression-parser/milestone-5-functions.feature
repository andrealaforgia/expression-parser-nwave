@feature-expression-parser @acceptance
Feature: Maths functions in any letter case (slice-05)
  A developer calls SQRT, ABS, CEIL and FLOOR with a bracketed argument in
  any letter case and composes them freely — CEIL and FLOOR round toward
  plus and minus infinity and return whole-number doubles — while an
  unknown function name, a name broken by a space, a missing bracket or a
  missing argument is refused at a precise position, and the square root
  of a negative number is refused as mathematically undefined.

  @slice-05 @covers-R18 @covers-R24 @contract-shape:pure-function
  Scenario: The square root of nine is three
    When the developer calculates the formula "SQRT(9)"
    Then the result is exactly 3.0

  @slice-05 @covers-R22 @contract-shape:pure-function
  Scenario: A function name works in any letter case
    When the developer calculates the formula "sQrt(4)"
    Then the result is exactly 2.0

  @slice-05 @covers-R20 @contract-shape:pure-function
  Scenario: Rounding up a negative number moves toward zero
    When the developer calculates the formula "CEIL(-2.5)"
    Then the result is exactly -2.0

  @slice-05 @covers-R21 @contract-shape:pure-function
  Scenario: Rounding down a negative number moves away from zero
    When the developer calculates the formula "FLOOR(-2.5)"
    Then the result is exactly -3.0

  @slice-05 @covers-R43 @covers-R19 @contract-shape:pure-function
  Scenario: Functions compose from the inside out
    When the developer calculates the formula "SQRT(ABS(-16))"
    Then the result is exactly 4.0

  @slice-05 @covers-R44 @covers-R2 @covers-R20 @covers-R21 @contract-shape:pure-function
  Scenario: Rounding up and rounding down decimals add to a whole number
    When the developer calculates the formula "CEIL(1.2) + FLOOR(1.8)"
    Then the result is exactly 3.0

  @slice-05 @covers-R45 @contract-shape:pure-function
  Scenario: A negated function result takes part in a bigger formula
    When the developer calculates the formula "-(3 + SQRT(4)) * 2"
    Then the result is exactly -10.0

  @slice-05 @error @covers-R30 @contract-shape:pure-function
  Scenario: An unknown function name is rejected where the name starts
    When the developer calculates the formula "FOO(1)"
    Then the formula is rejected as invalid at position 0

  @slice-05 @error @covers-R33 @contract-shape:pure-function
  Scenario: The square root of a negative number is mathematically undefined
    When the developer calculates the formula "SQRT(-1)"
    Then the formula is rejected as mathematically undefined

  @slice-05 @error @covers-R26 @contract-shape:pure-function
  Scenario: A function name broken by a space is not recognised
    When the developer calculates the formula "SQ RT(4)"
    Then the formula is rejected as invalid at position 0

  @slice-05 @error @covers-R24 @contract-shape:pure-function
  Scenario: A function without its brackets is rejected where the bracket should be
    When the developer calculates the formula "SQRT 4"
    Then the formula is rejected as invalid at position 5

  @slice-05 @error @covers-R24 @contract-shape:pure-function
  Scenario: A function with nothing between its brackets is rejected
    When the developer calculates the formula "SQRT()"
    Then the formula is rejected as invalid at position 5
