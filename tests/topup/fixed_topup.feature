Feature: Fixed top-up cancellation flow
  The required scenario goes from login to a cancelled bank payment.
  Payment is never completed.

  Scenario: F01 Cancel internet gateway payment and see a failed receipt
    Given the user is logged in
    When the user opens the top-up mini-app
    Then the operator list matches the operators API
    When the user starts an Irancell postpaid top-up
    Then the confirm page shows amount, charge type, and phone number
    And the payment ticket and methods match the selected top-up
    When the user pays through the internet gateway
    Then the payment select response is successful and contains a pay URL
    When the user cancels on the bank gateway
    Then the failed receipt shows the amount and tracking code
