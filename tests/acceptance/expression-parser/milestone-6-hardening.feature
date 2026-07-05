@feature-expression-parser @acceptance
Feature: Messy input fails safely and fast (slice-06)
  A developer feeds leading-dot decimals, any whitespace variant, huge
  formulas and deeply nested brackets — getting identical exact results or
  a position-accurate typed rejection ("expression too complex" beyond the
  documented limits), never a crash, never a different answer on a second
  run. Malformed literals are refused at the offending character.

  @slice-06 @covers-R3 @contract-shape:pure-function
  Scenario: A fraction can be written with a leading dot
    When the developer calculates the formula ".5 + .25"
    Then the result is exactly 0.75

  @slice-06 @covers-R25 @contract-shape:pure-function
  Scenario: A formula with no spaces at all gives the textbook answer
    When the developer calculates the formula "1+2*3"
    Then the result is exactly 7.0

  @slice-06 @covers-R25 @contract-shape:pure-function
  Scenario: Extra spaces everywhere do not change the answer
    When the developer calculates the formula "  1   +   2  *  3  "
    Then the result is exactly 7.0

  @slice-06 @error @covers-R26 @contract-shape:pure-function
  Scenario: A space inside a number is rejected at the stray dot
    When the developer calculates the formula "1 . 5"
    Then the formula is rejected as invalid at position 2

  @slice-06 @error @covers-R4 @contract-shape:pure-function
  Scenario: A number ending in a bare dot is rejected at that dot
    When the developer calculates the formula "1."
    Then the formula is rejected as invalid at position 1

  @slice-06 @error @covers-R4 @contract-shape:pure-function
  Scenario: Scientific notation is not part of the language
    When the developer calculates the formula "2e10"
    Then the formula is rejected as invalid at position 1

  @slice-06 @covers-R47 @contract-shape:pure-function
  Scenario: One hundred levels of brackets are handled
    When the developer calculates a formula wrapped in 100 levels of brackets
    Then the result is exactly 7.0

  @slice-06 @error @covers-R47 @contract-shape:pure-function
  Scenario: Brackets nested beyond the limit are refused, never a crash
    When the developer calculates a formula wrapped in 150 levels of brackets
    Then the formula is rejected as too complex

  @slice-06 @covers-R46 @contract-shape:pure-function
  Scenario: A formula just under ten thousand characters is handled
    # "1" + " + 1" x 2499 = 9 997 characters, within the 10 000 limit (D14)
    When the developer calculates a formula that adds the number one 2500 times
    Then the result is exactly 2500.0

  @slice-06 @error @covers-R46 @contract-shape:pure-function
  Scenario: A formula longer than ten thousand characters is refused
    # "1" + " + 1" x 2599 = 10 397 characters, beyond the 10 000 limit (D14)
    When the developer calculates a formula that adds the number one 2600 times
    Then the formula is rejected as too complex

  @slice-06 @error @covers-R47 @contract-shape:pure-function
  Scenario: An absurdly long chain of minus signs is refused, never a crash
    # "-" x 5000 + "7" = 5 001 chars — within the length limit; pins the
    # unary-rule grammar recursion (Phase C reloop, cycle 1)
    When the developer calculates a formula of 5000 minus signs before a number
    Then the formula is rejected as too complex

  @slice-06 @error @covers-R47 @contract-shape:pure-function
  Scenario: A power tower stacked beyond reason is refused, never a crash
    # "2^" x 3000 + "2" = 6 001 chars — within the length limit; pins the
    # right-associative exponent grammar recursion (Phase C reloop, cycle 1)
    When the developer calculates a power tower 3000 levels high
    Then the formula is rejected as too complex

  @slice-06 @covers-R49 @contract-shape:pure-function
  Scenario: The same formula always gives the same answer
    When the developer calculates the formula "SQRT(2) * 10 - 3" twice
    Then both results are identical
