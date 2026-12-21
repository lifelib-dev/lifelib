# Every model on modelx-cython commit HASH with modelx f83a55a: the compiler tree by git archive (modelx copied from
# $COMPILER), then accept_one.sh for each model, three at a time, into $SECH_WORK/pass_HASH.   pass_all.sh HASH
source $SECH_WORK/env.sh
HASH=$1; T=$SECH_TREES/c${HASH:0:7}-mf83a55a; G=${MODELX_CYTHON_GIT:?a clone of modelx-cython}
if [ ! -d $T/modelx-cython ]; then
  mkdir -p $T/modelx-cython; cp -r $COMPILER/modelx $T/
  git -C $G archive $HASH | tar -x -C $T/modelx-cython || { echo "tree failed"; exit 1; }
fi
printf '%s\n' MYGA_US_SEC VA_US_SEC IP_UK_SEC FIA_US_SEC RILA_US_SEC DIA_US_SEC IUL_US_SEC VUL_US_SEC WholeLife_US_SEC \
  UL_US_SEC ULSG_US_SEC SPIA_US_SEC PA_UK_SEC WP_UK_SEC WOL_UK_SEC Term_UK_SEC CI_UK_SEC ULB_UK_SEC Term_US_SEC \
  | TREE=$T O=$SECH_WORK/pass_${HASH:0:7} xargs -P 3 -I{} bash $SECH_REPO/sech/harness/runs/accept_one.sh {}
echo "pass ALLDONE"
