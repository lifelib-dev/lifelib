# Index-Participation Annuity (indexgebundene Rentenversicherung, Indexpolice)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Index_DE_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Index_DE_SEC` extends `Index_DE_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `Index_DE_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Index_DE_S/Index_DE_S
model-sec
Index_DE_SEC/Index_DE_SEC
sources
```
