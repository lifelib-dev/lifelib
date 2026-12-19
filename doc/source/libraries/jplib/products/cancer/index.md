# Cancer (がん保険)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Cancer_JP_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Cancer_JP_SEC` extends `Cancer_JP_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `Cancer_JP_SEC` follows it.
Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Cancer_JP_S/Cancer_JP_S
model-sec
Cancer_JP_SEC/Cancer_JP_SEC
sources
```
