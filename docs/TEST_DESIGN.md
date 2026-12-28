# Test Design

Designed cases sit next to the fixed cancellation scenario. Payment is never completed.
Parametrized rows count as one test case.

Amounts and prefixes are asserted from live API responses where the flow talks to the server.

| ID | Type | Goal | Technique | UI assertions | API assertions | Expected result | Why |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D01 | Positive | Detect operator from prefix | Equivalence partitioning | Selected operator chip matches the number | Prefix exists on that operator in `GET /top-ups/operators` | Correct operator is selected for MCI, Irancell, Rightel, Shatel | Wrong operator charges the wrong line |
| D02 | Positive | Own-number shortcut | Alternate input path | Phone equals login number, buy enabled | None | Shortcut fills the account phone | Users often charge their own line |
| D03 | Positive | Persian digits | Equivalence partitioning | Field stores English digits, buy enabled | `ticket.targetedCellNumber` is English | Persian input is accepted | Persian keyboards are common |
| D04 | Positive | Manual operator override | State transition | SIM sheet opens | `GET /top-ups/info/2` after switching MCI number to Irancell | New operator data is loaded | Ported numbers need a manual operator |
| D05 | Positive | Operator decision table | Decision table | SIM step shown only for MCI/Irancell/Rightel; amount chips match packages | `GET /top-ups/info/{id}` packages, min, max | UI packages equal API `chargePackages` | Operators do not share one flow |
| D06 | Positive | Shatel skips SIM type | Equivalence partitioning | No SIM sheet, amount sheet shown, confirm shows مستقیم | Ticket uses `operatorId=4` and the Shatel phone | Ticket is created | Shatel is the only operator without SIM type |
| D07 | Positive/Negative | Amazing charge | State transition | Custom amount hidden after toggle | Ticket request `chargeType=1`; UI message equals API `result.message` | Toggle changes charge type; this account currently gets HTTP 422 | Amazing charge is a separate product path |
| D08 | Positive | Irancell custom min/max | Boundary value | Continue enabled for 550000 and 22000000 | None; limits come from earlier info checks | Boundary amounts are accepted | Off-by-one amount bugs are common |
| D09 | Negative | Short phone | Boundary value | Buy disabled | No `POST /app-pay/ticket` | 10-digit number cannot continue | Basic length check |
| D10 | Negative | Invalid prefix | Equivalence partitioning | Unsupported message visible, buy disabled | No ticket | `021...` is rejected | Landline must not start a top-up |
| D11 | Negative | Amount outside range | Boundary value | Continue disabled, range error visible | No ticket | 549000 and 22001000 are rejected | Invalid orders must stop in UI |
| D12 | Negative | Amount factor | Equivalence partitioning | Continue disabled, factor error visible | No ticket | 550500 is rejected | `amountFactor` is 1000 |
| D13 | Negative | Fake number on real ticket API | Server-side negative | API error message visible | HTTP 422 and `result.message` | UI message equals API message | Task requires server-error message match |
| D14 | Negative | Mocked ticket error | Error guessing | Same API message visible, user stays on form | Mocked HTTP 422 | UI follows the mocked API message | Stable negative path without relying on provider state |
| D15 | Negative | Ticket request aborted | Error guessing | Offline title and retry button visible | Request aborted with `route.abort()` | User can retry | Mobile networks drop |
| D16 | Negative | Double continue click | Error guessing | Confirm page opens once | Exactly one `POST /app-pay/ticket` | No duplicate order | Duplicate payment risk |
| D17 | Positive | Refresh confirm page | State transition | Same amount remains | Ticket query stays the same; no new ticket POST | Refresh does not create a new order | Common user action |
| D18 | Positive | Switch credit to IPG | State transition | Default button is credit shortcut; after switch URL method is `PAYMENT_IPG` and button is تایید و پرداخت | No `POST /app-pay/select` before confirm | Gateway is selected without paying | Default credit must not be charged by accident |

## Exploratory findings

The automated cases above cover the required cancellation flow and the designed regression checks. During exploratory testing, several product issues were also found. They are listed here so the expected behaviour stays separate from the current implementation. They are not automated as passing tests, because a green suite should assert the intended product rules, not lock in known defects.

| ID | Severity | Finding | Observed behaviour |
| --- | --- | --- | --- |
| B01 | High | Invalid Rightel and Shatel numbers can reach payment | Numbers such as `09210000000` and `09980000000` create a ticket and open the confirm page with pay enabled. Similar MCI and Irancell numbers are rejected with HTTP 422 |
| B02 | High | Confirm page does not reconcile charge amount and payable amount | If `features` returns a different amount, the page shows both values and payment remains enabled |
| B03 | High | Receipt content is trusted from the URL | Changing the receipt `title` in the `data` query is enough to change the text on the official receipt |
| B04 | Medium | A valid MCI prefix is rejected by the form | `0912` is present in the operators API, but `09121234567` disables purchase and shows «شماره وارد شده پشتیبانی نمی‌شود.» |
| B05 | Medium | Decimal custom amounts are rewritten instead of rejected | `60000.0` becomes `600٬000` and continue stays enabled |
| B06 | Medium | Manual operator selection is not preserved | After choosing another operator, editing one digit of the phone resets the operator to the prefix default |
| B07 | Medium | Server errors are shown as a connectivity problem | HTTP 500 on operators or ticket shows «لطفا فیلترشکن خود را خاموش کنید.» and no retry action |
| B08 | Medium | SIM type options ignore prefix metadata | Prefix `0936` is limited to prepaid in the operators API, but the UI still offers postpaid, prepaid, and data |
| B09 | Medium | Payment timeout has no expiry message | When the confirm timer reaches `00:00`, the page stays open and the pay button remains visible |
| B10 | Medium | Failed receipt closes automatically | After cancelling at the bank, the receipt stays for about 10 seconds and then returns to the top-up form |
| B11 | Medium | Amount chips overflow on a narrow screen | At 320px width, some Irancell amount buttons are clipped |
| B12 | Medium | Formatted phone paste is truncated too early | `0935 000 0000` becomes `093500000` because length is limited before spaces are removed |
| B13 | Low | Empty operator list has no empty state | With no operators, the form shows no chips, disables purchase, and gives no explanation |
| B14 | Low | Missing payment methods still leave a pay action | If `features` returns no methods, confirm still shows `تایید و پرداخت` |
| B15 | Low | Negative custom amounts are rewritten | `-600000` becomes `600٬000` and continue stays enabled |
| B16 | Low | Phone validation messages are inconsistent | A 10-digit number only disables purchase; an invalid prefix such as `021...` shows an error message |
| B17 | Low | Country-code phone formats are rejected without guidance | `98935000000` and `9350000000` show the unsupported-number message |
| B18 | Low | Operators API contains a duplicate prefix | `0902` appears twice for Irancell |
| B19 | Low | Shatel amount limits are inconsistent | The info API max is higher than the largest package, and custom amount is not offered |
| B20 | Low | Invalid confirm ticket fails silently | A tampered `ticket` returns the user to the top-up form with no message |
| B21 | Low | Payment ticket is exposed in the confirm URL | The confirm page keeps `ticket` in the query string |
| B22 | Low | Payment methods are not exposed as radio options | The confirm page does not provide `radio` roles for the payment choices |
| B23 | Note | Amazing charge is unavailable for the tested Irancell line | The ticket request is rejected with HTTP 422, and the UI shows the API message |
| B24 | Note | Failed receipt wording differs from the task text | The receipt shows «ناموفق» rather than «عملیات ناموفق» |
