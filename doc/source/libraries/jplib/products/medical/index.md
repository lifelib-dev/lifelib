# Medical (医療保険)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Medical_JP_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Medical_JP_SEC` extends `Medical_JP_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `Medical_JP_SEC` follows it.
Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Medical_JP_S/Medical_JP_S
model-sec
Medical_JP_SEC/Medical_JP_SEC
sources
```
