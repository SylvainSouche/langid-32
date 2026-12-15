# Pure C++ speed benchmarks

Time CLD2, fastText and CLD3 without Python, on the same texts and with the same compiler
flags on every machine, to separate processor speed from binding and platform overhead.
Results and their use are described in [landscape](../../docs/models/landscape.md).

Input: a length-prefixed sample (uint32 little-endian byte length + UTF-8 text, repeated),
made from the JSONL sample of `evaluation/speed_probe.py --make-sample`:

    python3 -c "import json,struct,sys; o=open(sys.argv[2],'wb'); [o.write(struct.pack('<I',len(b))+b) for b in (json.loads(l).encode('utf-8','replace') for l in open(sys.argv[1]))]" sample.jsonl sample.bin

Sources: the sdists of `pycld2==0.42`, `fasttext-wheel==0.9.2` and `gcld3==3.0.13` from PyPI
(check their SHA-256 against PyPI). Each program prints the best of N runs after a warm-up and
a checksum that must match across machines.

    # CLD2 (from pycld2-0.42/): the .cc files listed in its setup.py
    c++ -O2 -w -Wno-narrowing -std=c++11 -Icld2/internal -Icld2/public <sources> bench_cld2.cc -o bench_cld2
    ./bench_cld2 sample.bin 10

    # fastText (from fasttext-wheel-0.9.2/src/): every .cc but main.cc
    c++ -O2 -std=c++17 -include cstdint -I. <sources> bench_ft.cc -o bench_ft
    ./bench_ft lid.176.bin sample.bin 5

    # CLD3 (from gcld3-3.0.13/): needs protobuf 3.21 (protoc, headers, library)
    mkdir -p src/cld_3/protos && protoc --cpp_out=src/cld_3/protos --proto_path=src \
        src/feature_extractor.proto src/sentence.proto src/task_spec.proto
    c++ -O2 -std=c++17 -w -Isrc <setup.py sources but language_identifier_main.cc> bench_cld3.cc -lprotobuf -o bench_cld3
    ./bench_cld3 sample.bin 5

On Windows, `x86_64-w64-mingw32-g++ ... -static` builds native programs for CLD2 and
fastText. CLD3 needs protobuf built for the same toolchain; under Cygwin it builds but runs
several times slower than natively, so Cygwin timings are not comparable.
