// Pure C++ timing of CLD2 on a fixed text sample: no Python, same call as pycld2.detect(bestEffort=True).
// Input: length-prefixed UTF-8 texts (uint32 little-endian length + bytes). Prints texts/s, best of N runs.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>
#include "encodings.h"
#include "compact_lang_det.h"

int main(int argc, char** argv) {
  if (argc < 2) { std::fprintf(stderr, "usage: bench_cld2 sample.bin [repeats]\n"); return 1; }
  int repeats = argc > 2 ? std::atoi(argv[2]) : 5;
  std::ifstream in(argv[1], std::ios::binary);
  std::vector<std::string> texts;
  uint32_t n;
  while (in.read(reinterpret_cast<char*>(&n), 4)) { std::string s(n, '\0'); in.read(&s[0], n); texts.push_back(s); }
  CLD2::CLDHints hints = {nullptr, nullptr, CLD2::UNKNOWN_ENCODING, CLD2::UNKNOWN_LANGUAGE};
  long checksum = 0;
  double best = 1e30;
  for (int r = 0; r < repeats + 1; ++r) {   // first run is warm-up
    auto start = std::chrono::steady_clock::now();
    for (const auto& t : texts) {
      CLD2::Language language3[3]; int percent3[3]; double score3[3]; int bytes_found, valid; bool reliable;
      CLD2::ExtDetectLanguageSummaryCheckUTF8(t.data(), (int)t.size(), true, &hints, CLD2::kCLDFlagBestEffort,
                                              language3, percent3, score3, nullptr, &bytes_found, &reliable, &valid);
      checksum += language3[0] + percent3[0];
    }
    double seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    if (r > 0 && seconds < best) best = seconds;
    if (r > 0) std::printf("run %d: %.3f s\n", r, seconds);
  }
  std::printf("{\"tool\": \"cld2-cpp\", \"texts\": %zu, \"texts_per_second\": %.1f, \"checksum\": %ld}\n",
              texts.size(), texts.size() / best, checksum);
  return 0;
}
