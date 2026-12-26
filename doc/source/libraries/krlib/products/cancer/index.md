# Cancer (암보험)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Cancer_KR_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Cancer_KR_SEC` extends `Cancer_KR_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `Cancer_KR_SEC` follows it.
Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Cancer_KR_S/Cancer_KR_S
model-sec
Cancer_KR_SEC/Cancer_KR_SEC
sources
```
