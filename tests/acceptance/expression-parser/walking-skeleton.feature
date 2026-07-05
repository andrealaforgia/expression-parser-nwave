@feature-expression-parser @acceptance
Feature: Formula string returns a number (slice-01, walking skeleton)
  A developer passes an arithmetic formula as text to the calculator and
  receives the exact numeric result back, or a precise rejection pointing
  at the offending character — proving the whole formula pipeline end to end.

  @slice-01 @walking_skeleton @driving_port @covers-R1 @contract-shape:pure-function
  Scenario: A whole-number formula returns its exact numeric value
    When the developer calculates the formula "42"
    Then the result is exactly 42.0

  @slice-01 @covers-R25 @contract-shape:pure-function
  Scenario: Spaces around a formula do not change its result
    When the developer calculates the formula "  7 "
    Then the result is exactly 7.0

  @slice-01 @covers-R52 @contract-shape:pure-function
  Scenario: A formula can be checked first and evaluated afterwards
    When the developer parses the formula "42" and then evaluates it
    Then the result is exactly 42.0

  @slice-01 @error @covers-R27 @contract-shape:pure-function
  Scenario: An empty formula is rejected, pointing at the start
    When the developer calculates an empty formula
    Then the formula is rejected as invalid at position 0

  @slice-01 @error @covers-R28 @contract-shape:pure-function
  Scenario: A formula made of an unrecognisable character is rejected at that character
    When the developer calculates the formula "@"
    Then the formula is rejected as invalid at position 0

  @slice-01 @error @covers-R31 @contract-shape:pure-function
  Scenario: Text after a complete formula is rejected at the leftover text
    When the developer calculates the formula "42 abc"
    Then the formula is rejected as invalid at position 3
