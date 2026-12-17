// Independent audit for Tessera 14 v7. One unordered plane per nonzero message.
// g++ -std=c++17 -O3 audit.cpp -o audit_bin
// ./audit_bin planes.txt answer.txt
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr int D = 14, Q = 1 << D, ROWS = Q - 1;
constexpr std::uint64_t PAIRS = std::uint64_t(Q) * (Q - 1) / 2;
constexpr std::size_t LIMIT = 2 * 1024 * 1024;
using Tag = std::uint16_t;
using Lane = std::uint64_t;
using Map = std::array<Tag, D>; // Images of basis vectors.
using WordList = std::vector<Tag>;

bool space(int ch) {
    return ch == 32 || (ch >= 9 && ch <= 13);
}

// All diagnostics are fixed strings so that JSON never includes file contents.
WordList read_words(const char* path, std::size_t count, bool cap) {
    std::ifstream in(path, std::ios::binary);
    if (!in) throw std::runtime_error("cannot open file");
    WordList words;
    words.reserve(count);
    std::size_t bytes = 0;
    int digits = 0, x = 0;
    auto finish = [&] {
        if (digits == 0) return;
        if (digits != 4) throw std::runtime_error("expected four hex digits");
        if (x >= Q) throw std::runtime_error("word exceeds 14 bits");
        if (words.size() == count) throw std::runtime_error("extra words");
        words.push_back(static_cast<Tag>(x));
        x = digits = 0;
    };
    for (int c; (c = in.get()) != -1;) {
        if (cap && ++bytes > LIMIT) throw std::runtime_error("file exceeds 2 MiB");
        if (space(c)) { finish(); continue; }
        if (++digits > 4) throw std::runtime_error("word too long");
        if (c >= 48 && c <= 57) x = 16 * x + c - 48;
        else if (c >= 97 && c <= 102) x = 16 * x + c - 87;
        else throw std::runtime_error("invalid byte");
    }
    if (in.bad()) throw std::runtime_error("read error");
    finish();
    if (words.size() != count) throw std::runtime_error("missing words");
    return words;
}

Tag evaluate(const Map& m, Tag x) {
    Tag out = 0;
    for (int j = 0; j < D; ++j) if ((x >> j) & 1) out ^= m[j];
    return out;
}

// Two vectors over GF(2) are independent exactly when they are
// distinct and nonzero.
bool independent(Tag a, Tag b) {
    return a != 0 && b != 0 && a != b;
}

// A nondegenerate binary plane is specified by the unordered triple of
// its nonzero elements. A degenerate image necessarily contains a zero
// in this triple, so it cannot equal any valid target.
using Plane = std::array<Tag, 3>;
Plane plane(Tag a, Tag b) {
    Plane p = {a, b, static_cast<Tag>(a ^ b)};
    std::sort(p.begin(), p.end());
    return p;
}

bool matches(const Map& m, const Tag* v) {
    return plane(evaluate(m, v[0]), evaluate(m, v[1])) == plane(v[2], v[3]);
}

// In each Lane, bit b is a matrix entry for the b-th pair. Each matrix
// consists of the column images written as rows. Transposition preserves rank.
struct Batch { Lane e[D][D]; };

// Standard row elimination, with all 64 pivot decisions made bitwise.
// If the current pivot is zero and a lower row has a one in that column,
// add the lower row to the pivot row first. Now every such lower row can
// be cleared. A missing pivot rules out full rank for that lane forever.
Lane full_rank(Batch& a) {
    Lane ok = ~Lane(0);
    for (int i = 0; i < D; ++i) {
        Lane pivot = a.e[i][i];
        for (int j = i + 1; j < D; ++j) {
            const Lane below = a.e[j][i];
            const Lane add = below & ~pivot;
            pivot |= below;
            for (int k = i + 1; k < D; ++k) {
                a.e[i][k] ^= a.e[j][k] & add;
                a.e[j][k] ^= a.e[i][k] & below;
            }
        }
        ok &= pivot;
        if (ok == 0) break;
    }
    return ok;
}

struct PairCount {
    std::uint64_t good = 0;
    int first_i = -1, first_j = -1;
};

PairCount all_pairs(const std::vector<Map>& maps) {
    static_assert(Q % 64 == 0, "whole batches required");
    std::vector<Batch> blocks(Q / 64, Batch{});
    for (int t = 0; t < Q; ++t)
        for (int j = 0; j < D; ++j)
            for (int k = 0; k < D; ++k)
                blocks[t / 64].e[j][k] |= Lane((maps[t][j] >> k) & 1) << (t % 64);
    PairCount counter;
    for (int s = 0; s < Q - 1; ++s) {
        Batch lhs;
        for (int j = 0; j < D; ++j)
            for (int k = 0; k < D; ++k)
                lhs.e[j][k] = Lane(0) - Lane((maps[s][j] >> k) & 1);
        for (int b = (s + 1) / 64; b < Q / 64; ++b) {
            const Lane valid = (b == (s + 1) / 64)
                ? (~Lane(0) << ((s + 1) % 64)) : ~Lane(0);
            Batch diff;
            for (int j = 0; j < D; ++j)
                for (int k = 0; k < D; ++k)
                    diff.e[j][k] = lhs.e[j][k] ^ blocks[b].e[j][k];
            const Lane good = full_rank(diff) & valid;
            counter.good += __builtin_popcountll(good);
            if (counter.first_i < 0 && good != valid) {
                counter.first_i = s;
                counter.first_j = 64 * b + __builtin_ctzll(valid ^ good);
            }
        }
    }
    return counter;
}
} // namespace

int main(int argc, char** argv) {
    if (argc != 3) {
        std::cout << R"({"status":"setup_error","reason":"usage: audit_bin planes.txt answer.txt"})" << '\n';
        return 2;
    }
    WordList planes, cols;
    try {
        planes = read_words(argv[1], ROWS * 4, false);
        for (std::size_t i = 0; i < planes.size(); i += 4)
            if (!independent(planes[i], planes[i+1]) || !independent(planes[i+2], planes[i+3]))
                throw std::runtime_error("invalid input: degenerate plane");
    }
    catch (const std::runtime_error& e) {
        std::cout << R"({"status":"setup_error","reason":")" << e.what() << "\"}\n";
        return 2;
    }
    try { cols = read_words(argv[2], ROWS * D, true); }
    catch (const std::runtime_error& e) {
        std::cout << R"({"status":"invalid","reason":")" << e.what() << "\"}\n";
        return 1;
    }
    int matched = 0, first_i = -1;
    std::vector<Map> maps(Q, Map{}); // Message 0 is fixed to the zero map.
    for (int i = 1; i < Q; ++i) {
        for (int j = 0; j < D; ++j) maps[i][j] = cols[D * (i-1) + j];
        if (matches(maps[i], &planes[4 * (i-1)])) ++matched;
        else if (first_i < 0) first_i = i;
    }
    const PairCount ranks = all_pairs(maps);
    const bool pass = matched == ROWS && ranks.good == PAIRS;
    std::cout << R"({"status":")" << (pass ? "pass" : "fail") << "\""
              << ",\"planes_matched\":" << matched << ",\"planes_total\":" << ROWS
              << ",\"full_rank_pairs\":" << ranks.good << ",\"pairs_total\":" << PAIRS
              << ",\"first_bad_plane\":";
    if (first_i < 0) std::cout << "null";
    else std::cout << first_i;
    std::cout << ",\"first_bad_pair\":";
    if (ranks.first_i < 0) std::cout << "null";
    else std::cout << '[' << ranks.first_i << ',' << ranks.first_j << ']';
    std::cout << "}\n";
    return pass ? 0 : 1;
}
