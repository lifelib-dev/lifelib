# One model on the compiler tree $TREE, into $O: the tables-only text's values (live, against the released model),
# build, check, compiled = live (cellwise.py) and instructions; the released text's build and instructions on the
# same tree; and the per-cell site comparison of the two builds.   TREE=... O=... accept_one.sh MODEL
source $SECH_WORK/env.sh
M=$1; O=${O:?output directory}; TREE=${TREE:?compiler tree}; mkdir -p $O/w $O/rel
W=$O/w/$M; RW=$O/rel/$M; rm -rf $W $W.strict $RW
$SECH_PY $H values $M $O/$M.values.json $TREE > $O/$M.values.log 2>&1; e1=$?
$SECH_PY $H build $M higher $TREE $W > $O/$M.build.log 2>&1; e2=$?
$SECH_PY $H check $M higher $TREE $W > $O/$M.check.log 2>&1; e3=$?
( cd $O && PYTHONPATH=$TREE/modelx-cython:$TREE/modelx PYTHON_GIL=0 RPIPE_KEYS=label \
  $SECH_PY $SECH_REPO/sech/harness/cellwise.py $M $W $O/$M.cellwise.json > $O/$M.cellwise.log 2>&1 ); e8=$?
$SECH_PY $H ir $M higher $TREE $W > $O/$M.ir.log 2>&1; e4=$?
$SECH_PY $H build $M released $TREE $RW > $O/$M.relbuild.log 2>&1
$SECH_PY $H ir $M released $TREE $RW > $O/$M.relir.log 2>&1
$SECH_PY $SECH_REPO/sech/harness/blocks_sites.py --compare $W/${M}H_nomx_cy $RW/${M}_nomx_cy > $O/$M.sites.log 2>&1; e7=$?
echo "$M done values $e1 build $e2 check $e3 cellwise $e8 ir $e4 sites $e7"
