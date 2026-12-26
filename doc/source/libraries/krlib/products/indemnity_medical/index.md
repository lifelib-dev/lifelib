# Indemnity Medical, 4th generation (실손의료보험, 4세대)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Medical_KR_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Medical_KR_SEC` extends `Medical_KR_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `Medical_KR_SEC` follows it.
Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Medical_KR_S/Medical_KR_S
model-sec
Medical_KR_SEC/Medical_KR_SEC
sources
```
