# Nursing Care (介護保険)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `LTC_JP_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `LTC_JP_SEC` extends `LTC_JP_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `LTC_JP_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
LTC_JP_S/LTC_JP_S
model-sec
LTC_JP_SEC/LTC_JP_SEC
sources
```
