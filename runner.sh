#!/usr/bin/env bash

export TOTAL=400
export QD_P3=200
export QD_P4=200

./run_experiment.sh 50% 50%
./run_iperf.sh 50% 50%
#./run_experiment.sh 10% 90%
#./run_experiment.sh 90% 10%
#./run_experiment.sh 70% 30%
