// Pure C++ timing of fastText prediction (k=20, as the Python wrapper asks) on a fixed text sample.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include "fasttext.h"

int main(int argc, char** argv) {
  if (argc < 3) { std::fprintf(stderr, "usage: bench_ft model.bin sample.bin [repeats]\n"); return 1; }
  int repeats = argc > 3 ? std::atoi(argv[3]) : 5;
  fasttext::FastText model;
  model.loadModel(argv[1]);
  std::ifstream in(argv[2], std::ios::binary);
  std::vector<std::string> texts;
  uint32_t n;
  while (in.read(reinterpret_cast<char*>(&n), 4)) {
    std::string s(n, '\0'); in.read(&s[0], n);
    for (auto& c : s) if (c == '\n' || c == '\r') c = ' ';   // the wrapper joins whitespace too
    texts.push_back(s + "\n");
  }
  double best = 1e30, checksum = 0;
  for (int r = 0; r < repeats + 1; ++r) {
    auto start = std::chrono::steady_clock::now();
    for (const auto& t : texts) {
      std::istringstream line(t);
      std::vector<std::pair<fasttext::real, std::string>> predictions;
      model.predictLine(line, predictions, 20, 0.0);
      if (!predictions.empty()) checksum += predictions[0].first;
    }
    double seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    if (r > 0) { std::printf("run %d: %.3f s\n", r, seconds); if (seconds < best) best = seconds; }
  }
  std::printf("{\"tool\": \"fasttext-cpp\", \"texts\": %zu, \"texts_per_second\": %.1f, \"checksum\": %.3f}\n",
              texts.size(), texts.size() / best, checksum);
  return 0;
}
