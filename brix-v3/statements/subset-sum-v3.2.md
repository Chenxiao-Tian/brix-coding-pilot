# Reconstruct an exact fixed-size aggregate

A collection contains 8,192 distinct positive integer readings. An aggregate is the ordinary integer sum of exactly 160 different entries. Recover a selection producing that aggregate. These synthetic readings may have statistical dependencies. The input order is arbitrary. Your submission only needs to satisfy the stated integer constraints. You may use any method.

Read /app/data/instance.json. Its fields n and k give the collection size and required cardinality. weights_decimal lists the readings as decimal integer strings and target_decimal is the aggregate as a decimal integer string. A solution exists.

Write /app/answer.json as a JSON object with "indices" equal to a list of exactly k distinct integers in the inclusive range 1 through n. Index 1 denotes the first reading. The list order does not matter. Any exact solution is accepted. Repeated entries, approximate or modular equality and signed coefficients do not qualify.
