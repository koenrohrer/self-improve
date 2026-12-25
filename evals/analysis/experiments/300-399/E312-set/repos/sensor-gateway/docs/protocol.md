# Frame format

A device sends one line of text per reading:

    W01;T;1840*CS

| Part | Meaning |
|------|---------|
| W01  | device id |
| T    | kind: T temperature, P pH, F flow |
| 1840 | value times 100 |
| CS   | checksum: sum of the bytes before the star, modulo 256, in hex |

A device repeats a frame when it gets no answer within 5 seconds.
Negative values are sent with a minus sign.
