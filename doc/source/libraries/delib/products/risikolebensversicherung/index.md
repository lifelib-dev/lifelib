# Term Life (Risikolebensversicherung)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `RLV_DE_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `RLV_DE_SEC` extends `RLV_DE_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `RLV_DE_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
RLV_DE_S/RLV_DE_S
model-sec
RLV_DE_SEC/RLV_DE_SEC
sources
```
