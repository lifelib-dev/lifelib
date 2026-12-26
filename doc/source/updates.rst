:html_theme.sidebar_secondary.remove:

Updates
=======


.. Latest Updates Begin



.. raw:: html

    <p><strong>Note:</strong>
    Follow <a href="https://www.linkedin.com/company/lifelib" target="_blank">lifelib on LinkedIn</a>
    for more frequent updates.</p>

* *26 December 2026:*
  lifelib :ref:`v0.17.8<relnotes_v0.17.8>` is released.
  Ten in-force models, one for each product of :mod:`~krlib`,
  are added. Each runs the library's ``_KR_S`` model for the product
  from a valuation date, projecting the policies in force there
  together with new business.

* *20 December 2026:*
  lifelib :ref:`v0.17.7<relnotes_v0.17.7>` is released.
  Nine in-force models, one for each product of :mod:`~jplib`,
  are added. Each runs the library's ``_JP_S`` model for the product
  from a valuation date, projecting the policies in force there
  together with new business.

* *5 December 2026:*
  lifelib :ref:`v0.17.6<relnotes_v0.17.6>` is released.
  Seven in-force models, one for each product of :mod:`~uklib`,
  are added. Each runs the library's ``_UK_S`` model for the product
  from a valuation date, projecting the policies in force there
  together with new business.

* *28 November 2026:*
  lifelib :ref:`v0.17.5<relnotes_v0.17.5>` is released.
  Two LIBOR market models are added to :mod:`~economic`,
  one generating risk-neutral scenarios fitted to an initial curve
  and one calculating the TVOG of savings policies under them.

* *22 November 2026:*
  lifelib :ref:`v0.17.4<relnotes_v0.17.4>` is released.
  Two G2++ interest rate models are added to :mod:`~economic`,
  one generating risk-neutral scenarios fitted to an initial yield
  curve and one calculating the TVOG of savings policies under them.
  lifelib now requires SciPy.

.. Latest Updates End

* *15 November 2026:*
  lifelib :ref:`v0.17.3<relnotes_v0.17.3>` is released.
  Twelve in-force models, one for each product of :mod:`~uslib`,
  are added. Each runs the library's ``_US_S`` model for the product
  from a valuation date, projecting the policies in force there
  together with new business. lifelib now requires Python 3.10 or
  newer.

* *10 October 2026:*
  lifelib :ref:`v0.17.2<relnotes_v0.17.2>` is released.
  :mod:`~delib`, a new library of ten reference liability cash flow
  projection models for German individual life, pension and
  biometric-risk products, including the Basisrente and Riester-Rente
  of the state-supported retirement layers and the disability income
  cover written against the statutory definition of disability, is
  added. The library is in its draft stage.

* *21 September 2026:*
  lifelib :ref:`v0.17.1<relnotes_v0.17.1>` is released.
  :mod:`~krlib`, a new library of ten reference liability cash flow
  projection models for Korean individual life, health and annuity
  products, including the indemnity medical cover held on 36 million
  contracts and the three other third-sector products written under the
  same statutory licence, is added. The library is in its draft stage.

* *13 September 2026:*
  lifelib :ref:`v0.17.0<relnotes_v0.17.0>` is released.
  :mod:`~frlib`, a new library of nine reference liability cash flow
  projection models for French individual life, savings and retirement
  products, including assurance vie on both of its supports and the
  creditor insurance sold with a mortgage, is added. The library is in
  its draft stage. The :mod:`~uslib`, :mod:`~uklib` and :mod:`~jplib`
  models move onto the same 0-based monthly grid, and the eight models
  that stepped annually are renamed from ``_A`` to ``_S``.

* *29 August 2026:*
  lifelib :ref:`v0.16.0<relnotes_v0.16.0>` is released.
  :mod:`~jplib`, a new library of nine reference liability cash flow
  projection models for Japanese individual life products, including
  the three third-sector products of medical, cancer and nursing care,
  is added. The library is in its draft stage.

* *22 August 2026:*
  lifelib :ref:`v0.15.0<relnotes_v0.15.0>` is released.
  :mod:`~uklib`, a new library of seven reference liability cash flow
  projection models for UK individual life products and the pension
  annuity, is added. The library is in its draft stage.

* *17 August 2026:*
  lifelib :ref:`v0.14.0<relnotes_v0.14.0>` is released.
  :mod:`~uslib`, a new library of twelve reference liability cash flow
  projection models for U.S. individual life and annuity products, is
  added. The library is in its draft stage.

* *9 Aug 2026:*
  New download available on the :doc:`download` page.

* *28 June 2026:*
  lifelib :ref:`v0.13.0<relnotes_v0.13.0>` is released.
  :mod:`~annuallife.TradLife_A_EX1`, a new nested-projection example that
  demonstrates a Solvency II Life capital calculation, is added to
  :mod:`~annuallife`. The :mod:`~solvency2` project is now deprecated.

* *17 May 2026:*
  lifelib :ref:`v0.12.0<relnotes_v0.12.0>` is released.
  :mod:`~annuallife`, a new library featuring the
  :mod:`~annuallife.TradLife_A` traditional life projection model, is added.
  :mod:`~simplelife` and its dependent projects are now deprecated.

* *10 Aug 2025:*
  New download available on the :doc:`download` page.

* *1 February 2025:*
  lifelib :ref:`v0.11.0<relnotes_v0.11.0>` is released.
  :mod:`~basiclife.BasicTerm_SC`, a new model optimized
  for generating a compiled model using `Cython <https://cython.org/>`_ with
  `modelx-cython <https://github.com/fumitoh/modelx-cython>`_ is introduced.

* *15 July 2024:*
  lifelib :ref:`v0.10.1<relnotes_v0.10.0>` is released.

* *7 July 2024:*
  lifelib :ref:`v0.10.0<relnotes_v0.10.0>` is released.
  :mod:`~appliedlife`, a new library for comprehensive production modeling is added.

* *18 February 2024:*
  lifelib :ref:`v0.9.5<relnotes_v0.9.5>` is released to support modelx 0.25.0.

* *23 December 2023:*
  lifelib :ref:`v0.9.4<relnotes_v0.9.4>` is released. Notebooks can now be opend and run on Google Colab.
  See :doc:`/notebooks`.

* *10 December 2023:*
  The :ref:`faq` page is added.

* *2 December 2023:*
  lifelib v0.9.3 is released. See :ref:`Release Notes<relnotes_v0.9.3>` for details.

* *19 August 2023:*
  lifelib v0.9.2 is released. Now recent modelx models in lifelib are available as self-contained Python packages.
  See :ref:`Release Notes<relnotes_v0.9.2>` for details.

* *8 July 2023:*
  lifelib v0.9.1 is released.
  a new notebook, :doc:`/libraries/ifrs17a/template_example2` is added in :mod:`~ifrs17a`.
  See :ref:`Release Notes<relnotes_v0.9.1>` for details.

* *13 May 2023:*
  lifelib v0.9.0 is released. :mod:`~ifrs17a`, a new library for IFRS 17 is added.
  See :ref:`Release Notes<relnotes_v0.9.0>` for details.

* *3 May 2023:*
  lifelib v0.8.1 is released. A new example, :doc:`/libraries/savings/savings_example4` is available in :mod:`~savings`.
  See :ref:`Release Notes<relnotes_v0.8.1>` for details.

* *19 Nov 2022:*
  lifelib v0.8.0 is released. New library :mod:`~economic_curves` is available.
  See :ref:`Release Notes<relnotes_v0.8.0>` for details.

* *10 Oct 2022:*
  lifelib v0.7.0 is released. See :ref:`Release Notes<relnotes_v0.7.0>` for details.

* *24 Sep 2022:*
  New download available on the :doc:`download` page.

* *28 Aug 2022:*
  lifelib v0.6.0 is released. See :ref:`Release Notes<relnotes_v0.6.0>` for details.

* *20 Aug 2022:*
  New video series, *Getting Started with lifelib* available on the :doc:`videos` page.

* *30 Jul 2022:*
  New download available on the :doc:`download` page.

* *9 Jul 2022:*
  lifelib v0.5.0 is released. See :ref:`Release Notes<relnotes_v0.5.0>` for details.

* *22 May 2022:*
  lifelib v0.4.1 is released. See :ref:`Release Notes<relnotes_v0.4.1>` for details.
  New download available on :doc:`download` page.

* *24 Apr 2022:*
  lifelib v0.3.3 is released. See :ref:`Release Notes<relnotes_v0.3.3>` for details.

* *13 Feb 2022:*
  New blog post, `"Modeling assets with QuantLib" <https://modelx.io/blog/2022/02/13/modeling-assets-with-quantlib/>`_,
  published on https://modelx.io .

* *6 Feb 2022:*
  lifelib is now available on `conda-forge <https://conda-forge.org/>`_.
  The :doc:`manual quickstart </quickstart/installation>` page is updated.

* *23 Jan 2022:*
  New blog post, `"Object-oriented actuarial model" <https://modelx.io/blog/2022/01/15/testing-lifelib-on-gpu/>`_,
  published on https://modelx.io .

* *15 Jan 2022:*
  New blog post, `"Testing lifelib on GPU" <https://modelx.io/blog/2022/01/15/testing-lifelib-on-gpu/>`_,
  published on https://modelx.io .

* *8 Jan 2022:*
  New blog post, `"Plan for lifelib with GPU" <https://modelx.io/blog/2022/01/08/plan-for-lifelib-with-gpu/>`_,
  published on https://modelx.io .

* *2 Jan 2022:*
  The :doc:`contribution guide<contributing>` is added.

* *25 Dec 2021:*
  New download available on :doc:`download` page.

* *23 Nov 2021:*
  lifelib v0.3.2 is released. See :ref:`Release Notes<relnotes_v0.3.2>` for details.

* *24 Oct 2021:*
  lifelib v0.3.1 is released. See :ref:`Release Notes<relnotes_v0.3.1>` for details.

* *9 Oct 2021:*
  lifelib v0.3.0 is released. See :ref:`Release Notes<relnotes_v0.3.0>` for details.
  New download available on :doc:`download` page.

* *28 Aug 2021:*
  lifelib v0.2.0 is released. See :ref:`Release Notes<relnotes_v0.2.0>` for details.
  New download available on :doc:`download` page.

* *23 Jul 2021:*
  lifelib v0.1.1 is released. See :ref:`Release Notes<relnotes_v0.1.1>` for details.
  New download available on :doc:`download` page.

* *9 Jul 2021:*
  lifelib v0.0.19 is released. See :ref:`releases` for details.
  New download available on :doc:`download` page.

* *29 May 2021:*
  This site is now based on `the PyData Sphinx theme <https://pydata-sphinx-theme.readthedocs.io/en/latest/>`_.

* *19 May 2021:*
  `modelx v0.15.0 <https://docs.modelx.io/en/latest/releases/relnotes_v0_15_0.html>`_
  and `spyder-modelx v0.8.0 <https://docs.modelx.io/en/latest/releases/spymx_relnotes_v0.8.0.html>`_
  are released. New download available on :doc:`download` page.

* *24 Apr 2021:*
  `spyder-modelx v0.7.0 <https://docs.modelx.io/en/latest/releases/spymx_relnotes_v0.7.0.html>`_
  is released. New download available on :doc:`download` page.

* *29 Mar 2021:*
  `spyder-modelx v0.6.0 <https://docs.modelx.io/en/latest/releases/spymx_relnotes_v0.6.0.html>`_
  and modelx v0.13.1 are released.
  New download available on :doc:`download` page.

* *14 Feb 2021:*
  lifelib v0.0.16 is released. See :ref:`releases` for details.
  New download available on :doc:`download` page.

* *6 Dec 2020:*
  lifelib v0.0.15 is released. See :ref:`releases` for details.
  New download available on :doc:`download` page.

* *24 May 2020:*
  New download available on :doc:`download` page.

* *10 May 2020:*
  New download available on :doc:`download` page.

* *29 April 2020:*
  New download available on :doc:`download` page.

* *22 April 2020:*
  lifelib with WinPython is available on :doc:`download` page.

* *18 April 2020:*
  lifelib v0.0.14 is released. See :ref:`releases` for details.


* *27 December 2019:*
  lifelib v0.0.13 is released. :doc:`smithwilson <projects/smithwilson>` project is added.

* *6 July 2019:*
  lifelib v0.0.12 is released. See :ref:`releases` for details.

* *24 March 2019:*
  lifelib v0.0.11 is released. See :ref:`releases` for details.

* *24 March 2019:*
  modelx v0.0.21 and spyder-modelx v0.0.9 is released.
  See `modelx documentation <http://docs.modelx.io/en/latest/index.html>`_
  for more details.

* *2 February 2019:*
  lifelib v0.0.10 is released. See :ref:`releases` for details.


* *2 December 2018:*
  New :doc:`quickstart/spyder` sub page is added in :doc:`quickstart/index`.

* *2 December 2018:*
  modelx v0.0.17 and spyder-modelx v0.0.6 is released.
  See `modelx documentation <http://docs.modelx.io/en/latest/index.html>`_
  for more details.

* *11 November 2018:*
  New notebook :doc:`IFRS17 Simulation (Lapse scenario) </notebooks>` is added.

* *3 October 2018:*
  Update :doc:`projects/ifrs17sim` to pay out profits each period.

* *3 October 2018:*
  Fix miscalculation in :func:`~ifrs17sim.projection.IntAccumCF` in :mod:`~ifrs17sim.projection`.

* *24 September 2018:*
  The landing page is updated.

* *5 August 2018:*
  lifelib v0.0.9 is released. See :ref:`releases` for details.

* *25 July 2018:*
  This site now supports HTTPS (https://lifelib.io).

* *24 June 2018:*
  Model structure diagrams are added in :doc:`projects/simplelife`,
  :doc:`projects/nestedlife` and :doc:`projects/ifrs17sim` pages.

* *17 June 2018:*
  lifelib v0.0.8 is released. See :ref:`releases` for details.

* *3 June 2018:*
  lifelib v0.0.7 is released. See :ref:`releases` for details.

* *3 June 2018:*
  Jupyter notebook for :doc:`projects/ifrs17sim` is added.

* *27 May 2018:*
  New **ifrs17sim** samples are added to :doc:`generated_examples/index`.

* *27 May 2018:*
  Jupyter notebook for :doc:`projects/ifrs17sim` is added.

* *27 May 2018*
  The theme of this site is updated.

* *7 May 2018:*
  lifelib v0.0.6 is released. See :ref:`releases` for details.

* *6 May 2018:*
  :doc:`generated_examples/index` are now executable online.

* *6 May 2018:*
  New :doc:`generated_examples/ifrs17sim/plot_csm_waterfall` sample is added.

* *28 April 2018:*
  Updated :doc:`quickstart/index` page.

* *21 April 2018:*
  New :doc:`whatsnew` pages are added.

* *1 April 2018:*
  New :doc:`generated_examples/index` pages are added.





-------

.. Dummy
