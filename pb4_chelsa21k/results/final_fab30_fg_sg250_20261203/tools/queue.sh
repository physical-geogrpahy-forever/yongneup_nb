#!/bin/bash
cd /tmp/fg
R=/home/claude/physical-geogrpahy-forever/yongneup_nb/pb4_chelsa21k/results/final_fab30_20261113
PB4_OUTLET_FIXED_GRADIENT=0.16833 python3 -W ignore run_any.py /tmp/fg/pkg/PB4Studio_v6.6.3_CHELSA21K $R/reference_run/run_config_CHELSA21K.json /tmp/fg2/run_full > /tmp/fg2/run_full.log 2>&1
PB4_OUTLET_FIXED_GRADIENT=auto python3 -W ignore run_any.py /tmp/fg/pkg_b1k/PB4Studio_v6.6.3_CHELSA21K $R/sensitivity/basin_1km2/run/run_config_CHELSA21K.json /tmp/fg2/run_b1k > /tmp/fg2/run_b1k.log 2>&1
PB4_OUTLET_FIXED_GRADIENT=0.16833 python3 -W ignore run_any.py /tmp/fg/pkg_frz/PB4Studio_v6.6.3_CHELSA21K $R/reference_run/run_config_CHELSA21K.json /tmp/fg2/run_frz > /tmp/fg2/run_frz.log 2>&1
PB4_SUBSTEP_BIOME4=1 PB4_OUTLET_FIXED_GRADIENT=0.16833 python3 -W ignore run_any.py /tmp/fg/pkg_sub/PB4Studio_v6.6.3_CHELSA21K $R/reference_run/run_config_CHELSA21K.json /tmp/fg2/run_sub dynamic > /tmp/fg2/run_sub.log 2>&1
echo QUEUE_DONE > /tmp/fg2/queue.done
