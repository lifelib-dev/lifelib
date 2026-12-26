# Critical Illness (CI보험)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `CI_KR_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `CI_KR_SEC` extends `CI_KR_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `CI_KR_SEC` follows it. Every source any of
them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
CI_KR_S/CI_KR_S
model-sec
CI_KR_SEC/CI_KR_SEC
sources
```
