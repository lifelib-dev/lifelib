# Basisrente (Rürup), Schicht 1

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Basis_DE_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Basis_DE_SEC` extends `Basis_DE_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `Basis_DE_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Basis_DE_S/Basis_DE_S
model-sec
Basis_DE_SEC/Basis_DE_SEC
sources
```
