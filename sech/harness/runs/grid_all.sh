# The domain grid of every model (live modelx on $PROPOSED's modelx), into $SECH_WORK/grid; MYGA also with --far.
source $SECH_WORK/env.sh
cd $SECH_REPO/sech/harness
for M in Term_US_SEC ULB_UK_SEC CI_UK_SEC WholeLife_US_SEC Term_UK_SEC SPIA_US_SEC WOL_UK_SEC UL_US_SEC IP_UK_SEC \
         PA_UK_SEC ULSG_US_SEC WP_UK_SEC VUL_US_SEC DIA_US_SEC IUL_US_SEC FIA_US_SEC VA_US_SEC RILA_US_SEC MYGA_US_SEC; do
  $SECH_PY domaingrid.py $M -j 4 > $SECH_WORK/grid/$M.log 2>&1; tail -1 $SECH_WORK/grid/$M.log
done
$SECH_PY domaingrid.py MYGA_US_SEC -j 4 --far > $SECH_WORK/grid/MYGA_US_SEC.far.log 2>&1; tail -1 $SECH_WORK/grid/MYGA_US_SEC.far.log
