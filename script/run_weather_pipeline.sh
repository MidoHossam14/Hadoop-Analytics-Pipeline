#!/bin/bash

# Load user config
if [ -f .env ]; then
    source .env
fi

# Set defaults
OUTPUT_DIR="${OUTPUT_DIR:-/mnt/d/weather_results}"
TEAM_MEMBER="${TEAM_MEMBER:-$(whoami)}"
DATA_YEAR="${DATA_YEAR:-1970}"

# Validate
if [ -z "$OUTPUT_DIR" ]; then
    echo "ERROR: Set OUTPUT_DIR in .env or export it"
    exit 1
fi


echo "Starting weather pipeline..."

# 1. Prepare data
echo "[1/4] Preparing data..."
# From WSL, copy and extract the tar.gz file
cp "/mnt/d/Mohamed/FCDS/CoursesActivities/Third-Level/DistributedProcessing/Project/Hadoop-Analytics-Pipeline/Hadoop-Analytics-Pipeline/data/1970.tar.gz" .
tar -xzf 1970.tar.gz


# 2. Upload to HDFS
echo "[2/4] Uploading to HDFS..."
hadoop fs -mkdir -p /weather/input 2>/dev/null
hadoop fs -put 1970/*.csv /weather/input/

# 3. Run Hadoop
echo "[3/4] Running Hadoop..."
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
    -files weather_mapper.py,weather_reducer.py \
    -mapper "python3 weather_mapper.py" \
    -reducer "python3 weather_reducer.py" \
    -input /weather/input \
    -output /weather/output

# 4. Get results
echo "[4/4] Getting results..."
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
hadoop fs -getmerge /weather/output results.txt
cp results.txt "${OUTPUT_DIR}/weather.txt"

echo "Done BY : _${TEAM_MEMBER} AT_${TIMESTAMP}"