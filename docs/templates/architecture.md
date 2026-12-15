# <Scope> — Architecture view

Status: <Proposed / Accepted with decision evidence>. Related ADR/spec: <link>.

## Question and boundaries

<What the diagram explains, current components, trust/provider boundaries and
ownership. Do not invent future modules just to fill the diagram.>

## Diagram and arrow semantics

<Replace this illustrative call-flow diagram with the relevant current view.
State whether arrows mean runtime calls, data flow or compile-time dependencies.
Use separate views when those directions differ. Mark proposed elements.>

```mermaid
flowchart LR
  Caller["Caller"] --> Interface["Public interface"]
  Interface --> Module["Module"]
```

## Boundary rules

<Allowed dependencies, forbidden coupling, contract/invariant authority and
failure/security behavior. Link the authoritative ADR rather than copying it.>

## Evidence and open questions

<Current files/contracts/tests supporting the view, actual validation, unresolved
details and decision evidence. A diagram is not runtime or build proof.>
