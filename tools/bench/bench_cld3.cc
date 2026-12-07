// Pure C++ timing of CLD3: same call as the gcld3 binding (FindTopNMostFreqLangs, 3 languages, 0-1000 bytes).
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>
#include "nnet_language_identifier.h"

int main(int argc, char** argv) {
  if (argc < 2) { std::fprintf(stderr, "usage: bench_cld3 sample.bin [repeats]\n"); return 1; }
  int repeats = argc > 2 ? std::atoi(argv[2]) : 5;
  std::ifstream in(argv[1], std::ios::binary);
  std::vector<std::string> texts;
  uint32_t n;
  while (in.read(reinterpret_cast<char*>(&n), 4)) { std::string s(n, '\0'); in.read(&s[0], n); texts.push_back(s); }
  chrome_lang_id::NNetLanguageIdentifier model(0, 1000);
  double best = 1e30, checksum = 0;
  for (int r = 0; r < repeats + 1; ++r) {
    auto start = std::chrono::steady_clock::now();
    for (const auto& t : texts) {
      auto results = model.FindTopNMostFreqLangs(t, 3);
      if (!results.empty()) checksum += results[0].probability;
    }
    double seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    if (r > 0) { std::printf("run %d: %.3f s\n", r, seconds); if (seconds < best) best = seconds; }
  }
  std::printf("{\"tool\": \"cld3-cpp\", \"texts\": %zu, \"texts_per_second\": %.1f, \"checksum\": %.3f}\n",
              texts.size(), texts.size() / best, checksum);
  return 0;
}
