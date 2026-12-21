微信精简审阅包，源完整归档 filling_series_results_20261218_171624.tar.gz，原件未改动。
保留：全部计算输入、结构、OUTCAR/OSZICAR、EIGENVAL、DOSCAR、脚本、作业状态，以及50% Ca/Ba密网格的完整vasprun.xml（便于BoltzTraP2后处理）。
删除的仅为本审阅副本中的CHGCAR/CHG、AECCAR、PROCAR等大文件及非必要中间文件；这些文件仍在原始完整归档中。
超过2MB的日志保留开头和末尾各64KB，并在中间明确标注省略；原始大日志仍完整保留。包括Ba75%约520MB的重复报错日志。
结果：50% Ca/Ba各三步正常结束，弛豫达到结构收敛，无电子不收敛警告；25%启动失败；75%电子发散，Ca手动终止、Ba最终EDDDAV/ZHEGV错误退出。失败体系下游未运行。
当前PBE密网格本征值的采样带边能差：Ca50% 0.195170eV；Ba50% 0.095601eV。不是HSE结果，也不是已证明的全布里渊区收敛带隙。
本包适合审阅、能带/DOS复查及使用保留vasprun.xml进行输运后处理；不包含重新进行Bader分析所需的完整电荷密度，也不是完整续算备份。
保留原始tar.gz，不用本包替代完整备份。审阅包内容及省略记录见review_manifest.json。
