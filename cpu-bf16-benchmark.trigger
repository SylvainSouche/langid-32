benchmark=cpu-bf16-gemm
replicas=256
runner=ubuntu-latest
pytorch=torch==2.6.0+cpu
precision=bfloat16
threads=1
matrix_sizes=1024,2048,4096
benchmark_cap_seconds=20
per_matrix_budget_seconds=5
progress_interval_seconds=1
record_partial_results=true
max_parallel=20
scheduler=fifo-shared-atomic-contents-api
shards=256
worker_cap=5h48m
job_timeout=6h
no_cpu_ranking=true
launch_revision=fifo-worker-fix-2
launch_revision=artifact-isolation-fix

lease_seconds=300
cas_retries=180
cas_backoff=exponential-jitter
persist_result_before_ack=true
aggregate_glob=bf16-worker-results-*.jsonl
validate_all_256_shards=true
launch_revision=leased-queue-aggregate-fix

result_storage=worker_artifacts_only
no_per_shard_contents_api_writes=true
require_complete_1024_2048_4096=true
revision=artifact-only-results-fix-1

revision=batch-lease-16-artifact-once
batch_size=16
lease_seconds=1200
shared_queue_writes=2_per_batch
runner_artifact_uploads=once_per_runner
stage_artifacts_even_on_worker_failure=true
verify_all_256_distinct_successful_shards=true

revision=bf16-batch-lease-regex-and-rate-limit-fix
