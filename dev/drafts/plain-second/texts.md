# Texts for the version that brings 357 (only when it holds)

**CHANGELOG:** The secret guard now also stops a password that is told in plain words: "the password was changed to X", "the password reads X", "password [X]", "X is the password", and the word "password" on one line with X on the next. And it no longer takes a checksum for a key in "token (sha256) = (<checksum>)".

**docs/limits.md,** in place of the two sentences "Some sentences about a password get past it too ..." and "The other way round, a checksum in round brackets ...":

> Since VERSION it also stops a password told in plain words: "the password was changed to X", "the password reads X", "password [X]", "X is the password", and the word alone on one line with X on the next (experiment 357: PERCENT of made-up ones in sentences by somebody who had not seen the guard). Still saved in such sentences: a password without a digit, one that looks like the name of a method or a product (Windows11), a word with a number in square brackets ("password [Lantern63]") or where the line names something else as well ("the password dashboard was changed to Lantern63"), "login admin / X", and other wordings.

**dev/IMPROVEMENTS.md,** row 77: done, with the numbers of the count, for five of the six ways; "login admin / X" is a known limit.
