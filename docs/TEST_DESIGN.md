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
| D10 | Negative | Invalid prefix | Equivalence partitioning | Unsupported message visible, buy disabled | Operators response structure; prefix `0211` absent; no ticket | `021...` is rejected | Landline must not start a top-up |
| D11 | Negative | Amount outside range | Boundary value | Continue disabled, range error visible | `GET /top-ups/info/2` min/max ints; no ticket | 549000 and 22001000 are rejected | Invalid orders must stop in UI |
| D12 | Negative | Amount factor | Equivalence partitioning | Continue disabled, factor error visible | `GET /top-ups/info/2` `amountFactor`; no ticket | 550500 is rejected | `amountFactor` is 1000 |
| D13 | Negative | Fake number on real ticket API | Server-side negative | API error message visible | HTTP 422 and `result.message` | UI message equals API message | Task requires server-error message match |
| D14 | Negative | Mocked ticket error | Error guessing | Same API message visible, user stays on form | Mocked HTTP 422 | UI follows the mocked API message | Stable negative path without relying on provider state |
| D15 | Negative | Ticket request aborted | Error guessing | Offline title and retry button visible | Request aborted with `route.abort()` | User can retry | Mobile networks drop |
| D16 | Negative | Double continue click | Error guessing | Confirm page opens once | Exactly one `POST /app-pay/ticket` | No duplicate order | Duplicate payment risk |
| D17 | Positive | Refresh confirm page | State transition | Same amount remains | Ticket query stays the same; no new ticket POST | Refresh does not create a new order | Common user action |
| D18 | Positive | Switch credit to IPG | State transition | Default button is credit shortcut; after switch URL method is `PAYMENT_IPG` and button is تایید و پرداخت | No `POST /app-pay/select` before confirm | Gateway is selected without paying | Default credit must not be charged by accident |
