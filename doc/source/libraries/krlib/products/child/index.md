# Children's Insurance (어린이보험), with 태아가입

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Child_KR_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Child_KR_SEC` extends `Child_KR_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `Child_KR_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Child_KR_S/Child_KR_S
model-sec
Child_KR_SEC/Child_KR_SEC
sources
```
