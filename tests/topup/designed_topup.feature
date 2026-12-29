Feature: Designed top-up scenarios
  Extra positive and negative cases around the fixed cancellation flow.
  Payment is never completed.

  Background:
    Given the user is logged in
    And the designed top-up page is open

  Scenario Outline: D01 Operator is detected from the phone prefix
    When the user types phone "<phone>"
    Then the selected operator is "<operator>"
    And the operators API maps prefix "<prefix>" to "<operator>"

    Examples:
      | phone        | operator     | prefix |
      | 09101234567  | همراه اول    | 0910   |
      | ACCOUNT      | ایرانسل      | ACCOUNT_PREFIX |
      | 09211234567  | رایتل        | 0921   |
      | 09981234567  | شاتل‌موبایل  | 0998   |

  Scenario: D02 Own-number shortcut fills the logged-in phone
    When the user taps the own-number shortcut
    Then the phone field contains the logged-in number
    And the buy button is enabled

  Scenario: D03 Persian digits are accepted in the phone field
    When the user types the top-up phone with Persian digits
    Then the phone field contains the English top-up phone
    And the buy button is enabled
    When the user continues an Irancell postpaid purchase
    Then the ticket request contains the English top-up phone

  Scenario: D04 Manual operator change loads the new operator packages
    When the user types phone "09101234567"
    And the user selects operator "ایرانسل"
    And the user starts the purchase
    Then the info API is called for operator "2"
    And the SIM type sheet is visible

  Scenario Outline: D05 Each operator shows packages from the info API
    When the user types phone "<phone>"
    And the user selects operator "<operator>"
    And the user starts the purchase
    Then the SIM type step is "<needs_sim>"
    And the visible amounts match the info API for "<operator>"

    Examples:
      | phone        | operator     | needs_sim |
      | 09101234567  | همراه اول    | yes       |
      | ACCOUNT      | ایرانسل      | yes       |
      | 09211234567  | رایتل        | yes       |
      | 09981234567  | شاتل‌موبایل  | no        |

  Scenario: D06 Shatel skips SIM type and creates a ticket
    When the user types phone "09981234567"
    And the user starts the purchase
    Then the SIM type sheet is hidden
    And the amount sheet is visible
    When the user continues to the confirm page
    Then the ticket request uses operator "4" and phone "09981234567"
    And the confirm page shows charge type "مستقیم"

  Scenario: D07 Amazing charge hides custom amount and sends charge type 1
    When the user opens Irancell postpaid amounts
    And the user enables amazing charge
    Then the custom amount field is hidden
    When the user continues the selected purchase
    Then the ticket request uses charge type 1
    And the ticket result message matches the UI

  Scenario Outline: D08 Custom amount accepts Irancell min and max
    When the user opens Irancell postpaid amounts
    And the user enters custom amount "<amount>"
    Then the continue button is enabled

    Examples:
      | amount   |
      | 550000   |
      | 22000000 |

  Scenario: D09 Short phone number disables purchase
    When the user types a 10-digit top-up phone
    Then the buy button is disabled
    And no payment ticket is sent

  Scenario: D10 Invalid prefix shows an unsupported-number error
    When the user types phone "02112345678"
    Then the unsupported phone message is visible
    And the buy button is disabled
    And the operators API response has a valid structure
    And the operators API does not support prefix "0211"
    And no payment ticket is sent

  Scenario Outline: D11 Custom amount outside the Irancell range is rejected
    When the user opens Irancell postpaid amounts
    And the user enters custom amount "<amount>"
    Then the continue button is disabled
    And the amount range error is visible
    And the info API returns Irancell amount limits
    And no payment ticket is sent

    Examples:
      | amount   |
      | 549000   |
      | 22001000 |

  Scenario: D12 Custom amount that is not a multiple of 1000 is rejected
    When the user opens Irancell postpaid amounts
    And the user enters custom amount "550500"
    Then the continue button is disabled
    And the amount factor error is visible
    And the info API returns Irancell amount limits
    And no payment ticket is sent

  Scenario: D13 Fake valid-looking number fails ticket creation
    When the user types phone "09350000000"
    And the user starts the purchase
    And the user selects SIM type "دائمی"
    And the user continues the selected purchase
    Then the ticket response status is 422
    And the ticket result message matches the UI

  Scenario: D14 Mocked ticket error shows the API message
    Given the ticket API returns a provider error
    When the user opens Irancell postpaid amounts
    And the user continues the selected purchase
    Then the ticket response status is 422
    And the ticket result message matches the UI
    And the user stays on the top-up form

  Scenario: D15 Offline ticket request shows the retry page
    Given the ticket API is aborted
    When the user opens Irancell postpaid amounts
    And the user continues the selected purchase
    Then the offline retry page is visible

  Scenario: D16 Double click on continue sends one ticket
    When the user opens Irancell postpaid amounts
    And the user double-clicks continue
    Then only one ticket request is sent
    And the confirm page is open

  Scenario: D17 Refreshing confirm keeps the same ticket
    When the user opens Irancell postpaid amounts
    And the user continues to the confirm page
    And the user refreshes the confirm page
    Then the confirm ticket stays the same
    And no new ticket request is sent after refresh

  Scenario: D18 Switching from credit to internet gateway does not pay yet
    When the user opens Irancell postpaid amounts
    And the user continues to the confirm page
    Then the default pay button is the credit shortcut
    When the user selects the internet gateway
    Then the confirm method is internet payment
    And the pay button is confirm and pay
    And no select request is sent
