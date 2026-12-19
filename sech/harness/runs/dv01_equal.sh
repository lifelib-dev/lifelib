# dv01_sech against dv01_sec on the shipped book: each runner's live report, and dv01_sech compiled on $COMPILER at
# 1 and 4 workers, Direct and Collect, into $SECH_WORK/dv01; dv01_compare.py compares the reports.
source $SECH_WORK/env.sh
mkdir -p $SECH_WORK/dv01 && cd $SECH_WORK/dv01
P=lifelib/libraries/uslib/products/fixed_deferred_annuity
export PYTHON_GIL=0
PYTHONPATH="$COMPILER/modelx-cython:$COMPILER/modelx:$DV01_SEC_SRC" $SECH_PY $DV01_SEC_SRC/$P/run_dv01_sec.py --json sec_live.json > sec_live.log 2>&1
export PYTHONPATH="$COMPILER/modelx-cython:$COMPILER/modelx:$SECH_REPO"
R=$SECH_REPO/$P/run_dv01_sech.py
$SECH_PY $R --json live.json > live.log 2>&1
rm -rf build; $SECH_PY $R --compiled --build build --workers 1 --json comp1.json > comp1.log 2>&1
$SECH_PY $R --compiled --build build --workers 1 --collect --json coll1.json > coll1.log 2>&1
$SECH_PY $R --run build --workers 4 2> comp4.log | tail -1 > comp4.json
$SECH_PY $R --run build --workers 4 --collect 2> coll4.log | tail -1 > coll4.json
$SECH_PY $SECH_REPO/sech/harness/runs/dv01_compare.py sec_live.json live.json comp1.json coll1.json comp4.json coll4.json
