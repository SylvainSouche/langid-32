benchmark=cpu-fp16-gemm
replicas=256
runner=ubuntu-latest
pytorch=torch==2.6.0+cpu
precision=float16
threads=1
matrix_sizes=1024,2048,4096
max_parallel=20
