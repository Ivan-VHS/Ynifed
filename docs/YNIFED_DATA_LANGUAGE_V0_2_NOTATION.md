# Ynifed Data Language 0.2 — Ribbon Notation proposal

**Owner:** Ynifed  
**Source proposal:** `.ynq2`  
**Status:** syntax and semantic proposal only; the executable C11 implementation remains YDL 0.1 and continues to accept `.ynq`.

## 1. Why a separate profile

YDL 0.1 currently uses familiar database vocabulary and a SQL-shaped query phrase. The 0.2 proposal gives Ynifed a record-ribbon notation built from three distinct source marks:

- `!` attaches an invariant to a shape;
- `+` contributes one immutable source record;
- `?` selects records from the declared collection;
- `=>` names the result projection.

The marks are grammar, not decoration. They correspond to schema, append and read operations. There is no UPDATE or DELETE operation in this proposed source profile.

## 2. Example

~~~ynq2
YNQ / 0.2
VAULT portfolio

SHAPE Account {
  id      : KEY
  owner   : TEXT
  balance : MONEY<USD>
  ! balance >= 0.00 USD
}

+ Account | "acct-1" | "core" | 1250.50 USD
+ Account | "acct-2" | "studio" | 42.00 USD

? Account [ balance >= 100.00 USD & owner == "core" ] => rows
~ rows ORDER BY balance ASC
~~~

This fixture demonstrates notation only. It is not accepted by the current YDL 0.1 parser.

## 3. Core grammar

~~~ebnf
document     = header, vault, { shape | record | query | order } ;
header       = "YNQ", "/", "0.2" ;
vault        = "VAULT", identifier ;
shape        = "SHAPE", identifier, "{", field, { field }, "}" ;
field        = identifier, ":", type, [ invariant ] ;
invariant    = "!", expression ;
record       = "+", identifier, "|", value, { "|", value } ;
query        = "?", identifier, "[", predicate, "]", "=>", identifier ;
order        = "~", identifier, "ORDER BY", identifier, direction ;
direction    = "ASC" | "DESC" ;
type         = "KEY" | "TEXT" | "INT" | "BOOL"
             | "MONEY", "<", currency, ">"
             | "QUANTITY", "<", unit, ">" ;
~~~

The full implementation grammar must define escaping, comments, whitespace, expression precedence and source spans before the profile can be executable.

## 4. Semantics

- A `SHAPE` declares an ordered record layout. Field order is part of the source contract.
- A `!` invariant is checked before a record is admitted.
- A `+` record is immutable source material. Duplicate keys and incomplete rows are rejected.
- A `?` query scans only records already declared in the same document. Predicates are typed and unit-checked before evaluation.
- A `~` order directive creates a stable projection order. It cannot mutate source records.
- A query result is bound to the schema version, source digest and selected record positions.
- MONEY remains exact minor-unit arithmetic. Currencies never convert implicitly. QUANTITY units must match unless a future explicit conversion table is declared.
- Missing values are not invented. Unsupported types, malformed rows or failed invariants fail the document closed.

## 5. What this profile is not

It is not SQL with renamed verbs, a general-purpose language, a persistent database engine, a distributed transaction system, or a query service. It does not add joins, triggers, stored procedures, arbitrary functions, dynamic imports, network access or mutation of external storage.

## 6. Compatibility gate

YDL 0.1 remains the only implemented profile. A future 0.2 parser must use a distinct parser entry point, reject ambiguous extension routing, preserve exact decimal/currency behavior, and ship positive and negative fixtures before any release claims support.
