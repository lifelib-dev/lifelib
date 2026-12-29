# Riester-Rente, Schicht 2

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Riester_DE_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Riester_DE_SEC` extends `Riester_DE_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `Riester_DE_SEC` follows it.
Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Riester_DE_S/Riester_DE_S
model-sec
Riester_DE_SEC/Riester_DE_SEC
sources
```
