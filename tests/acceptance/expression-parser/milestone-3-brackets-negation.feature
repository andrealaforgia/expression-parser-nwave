@feature-expression-parser @acceptance
Feature: Brackets and negation control order (slice-03)
  A developer overrides the calculation order with round brackets, nests
  them freely, and negates any value with a leading minus — while empty
  brackets, unbalanced brackets and a leading plus are refused with a
  precise position, and a division that only becomes zero inside brackets
  is still refused as a division by zero.

  @slice-03 @covers-R38 @covers-R14 @contract-shape:pure-function
  Scenario: Brackets change the order of calculation
    When the developer calculates the formula "(1 + 2) * 3"
    Then the result is exactly 9.0

  @slice-03 @covers-R15 @contract-shape:pure-function
  Scenario: Brackets nest inside brackets
    When the developer calculates the formula "2 * (10 - (2 + 3))"
    Then the result is exactly 10.0

  @slice-03 @covers-R10 @contract-shape:pure-function
  Scenario: A leading minus negates a number
    When the developer calculates the formula "-3"
    Then the result is exactly -3.0

  @slice-03 @covers-R10 @covers-R14 @contract-shape:pure-function
  Scenario: A leading minus negates a whole bracketed group
    When the developer calculates the formula "-(2 + 1)"
    Then the result is exactly -3.0

  @slice-03 @covers-R12 @contract-shape:pure-function
  Scenario: Negating twice restores the original value
    When the developer calculates the formula "--3"
    Then the result is exactly 3.0

  @slice-03 @covers-R10 @contract-shape:pure-function
  Scenario: A negated number can stand inside a product
    When the developer calculates the formula "4 * -2"
    Then the result is exactly -8.0

  @slice-03 @error @covers-R13 @contract-shape:pure-function
  Scenario: A leading plus is not a valid way to write a number
    When the developer calculates the formula "+3"
    Then the formula is rejected as invalid at position 0

  @slice-03 @error @covers-R17 @contract-shape:pure-function
  Scenario: Empty brackets are rejected where the content is missing
    When the developer calculates the formula "()"
    Then the formula is rejected as invalid at position 1

  @slice-03 @error @covers-R16 @contract-shape:pure-function
  Scenario: A bracket left open is rejected where the closing bracket is missing
    When the developer calculates the formula "(1"
    Then the formula is rejected as invalid at position 2

  @slice-03 @error @covers-R16 @contract-shape:pure-function
  Scenario: A closing bracket that was never opened is rejected at that bracket
    When the developer calculates the formula "(1 + 2) + 3)"
    Then the formula is rejected as invalid at position 11

  @slice-03 @error @covers-R32 @contract-shape:pure-function
  Scenario: A division that only becomes zero inside brackets is still refused
    When the developer calculates the formula "1 / (2 - 2)"
    Then the formula is rejected because of a division by zero
