@feature-expression-parser @acceptance
Feature: Everyday arithmetic computes correctly (slice-02)
  A developer writes plus, minus, times and divide formulas and gets the
  textbook answer — multiplication and division bind tighter than addition
  and subtraction, chains are worked left to right, and dividing by zero
  is refused with a dedicated error instead of infinity.

  @slice-02 @covers-R37 @covers-R6 @covers-R8 @contract-shape:pure-function
  Scenario: Multiplication is done before addition
    When the developer calculates the formula "1 + 2 * 3"
    Then the result is exactly 7.0

  @slice-02 @covers-R6 @contract-shape:pure-function
  Scenario: A product of two numbers is exact
    When the developer calculates the formula "6 * 7"
    Then the result is exactly 42.0

  @slice-02 @covers-R7 @contract-shape:pure-function
  Scenario: Division gives the exact fractional answer
    When the developer calculates the formula "7 / 2"
    Then the result is exactly 3.5

  @slice-02 @covers-R7 @contract-shape:pure-function
  Scenario: A chain of divisions is worked left to right
    When the developer calculates the formula "8 / 4 / 2"
    Then the result is exactly 1.0

  @slice-02 @covers-R42 @covers-R9 @contract-shape:pure-function
  Scenario: A chain of subtractions is worked left to right
    When the developer calculates the formula "10 - 2 - 3"
    Then the result is exactly 5.0

  @slice-02 @covers-R9 @contract-shape:pure-function
  Scenario: Subtracting twice takes each amount off in turn
    When the developer calculates the formula "8 - 4 - 2"
    Then the result is exactly 2.0

  @slice-02 @error @covers-R32 @contract-shape:pure-function
  Scenario: Dividing by zero is refused with a dedicated error
    When the developer calculates the formula "1 / 0"
    Then the formula is rejected because of a division by zero

  @slice-02 @error @covers-R32 @contract-shape:pure-function
  Scenario: A division by zero anywhere in the formula is refused
    When the developer calculates the formula "1 / 0 + 5"
    Then the formula is rejected because of a division by zero

  @slice-02 @error @covers-R29 @contract-shape:pure-function
  Scenario: A formula ending in an operator is rejected where the number is missing
    When the developer calculates the formula "2 +"
    Then the formula is rejected as invalid at position 3

  @slice-02 @error @covers-R29 @contract-shape:pure-function
  Scenario: An operator in place of a number is rejected at that operator
    When the developer calculates the formula "2 * / 3"
    Then the formula is rejected as invalid at position 4
