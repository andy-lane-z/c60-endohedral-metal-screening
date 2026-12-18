新填充率系列提交包：Ca/Ba × 25/50/75% × 弛豫/静态/密网格，共18任务。
本包未在超算提交；需上传整个目录至 /public/home/xinyuez2025/C60/filling_series_20261217 。不要解压覆盖1215旧批次。
先运行 python3 submit_filling_series.py 生成赝势、核对输入并准备提交脚本，不提交。
再运行 python3 submit_filling_series.py --submit 提交18个任务。6个1_relax独立，12个下游afterok依赖。
不要另外运行原run.slurm或批量find-sbatch，以免重复提交或绕过依赖检查。
使用原包物理设置，只将并行设置改为此前使用的2节点，每节点32进程，总64；KPAR1/NCORE8。
本包没有修复25%原输入的已知电子发散。若复现BRMIX失控，应停止该任务并留档，勿将未收敛结果用于论文。
调度成功并不保证物理收敛：下游还检查OUTCAR正常结束及收敛标记。依赖链不保证等待时间、完成时间或科学正确性。
提交记录submitted_jobs.json用于防重复；提交中途出错时不要删记录盲目重交，先核对squeue和记录。
预设赝势库 /public/home/xinyuez2025/vasp/pmg_potcars/POT_GGA_PAW_PBE ，只读取POTCAR_SPEC指定的精确数据集。
原包不含BoltzTraP2或Bader脚本，也不含新HSE/ADP任务；README中的58个是完整第二阶段概览，不是本包任务数量。
本次不操作旧的HSE任务、不取消旧依赖、不自动启动Bader/BoltzTraP2。
