# Immediate Life Annuity (sofortbeginnende Rentenversicherung)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Sofort_DE_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Sofort_DE_SEC` extends `Sofort_DE_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `Sofort_DE_SEC` follows it.
Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Sofort_DE_S/Sofort_DE_S
model-sec
Sofort_DE_SEC/Sofort_DE_SEC
sources
```
