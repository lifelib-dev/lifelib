# Long-Term Care Annuity (Pflegerentenversicherung)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Pflege_DE_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Pflege_DE_SEC` extends `Pflege_DE_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `Pflege_DE_SEC` follows it.
Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Pflege_DE_S/Pflege_DE_S
model-sec
Pflege_DE_SEC/Pflege_DE_SEC
sources
```
