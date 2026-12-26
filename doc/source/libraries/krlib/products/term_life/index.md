# Term Life (정기보험)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Term_KR_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Term_KR_SEC` extends `Term_KR_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `Term_KR_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Term_KR_S/Term_KR_S
model-sec
Term_KR_SEC/Term_KR_SEC
sources
```
