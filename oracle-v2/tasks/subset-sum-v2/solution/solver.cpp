// Exact fixed-cardinality subset sum, using a necessary 64-bit modular filter.
// No witness, target-specific indices, RNG seed, or answer file is read.
#include <algorithm>
#include <bit>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

// Minimal unsigned arbitrary-precision integer. Only decimal parsing, addition,
// equality, and the low 64 bits are needed; no third-party library is required.
struct Big {
    std::vector<std::uint32_t> limbs{0};
    Big() = default;
    explicit Big(const std::string& s) {
        if (s.empty()) throw std::runtime_error("empty integer");
        for (const char c : s) {
            if (c < '0' || c > '9') throw std::runtime_error("expected unsigned decimal integer");
            std::uint64_t carry = c - '0';
            for (auto& limb : limbs) {
                const std::uint64_t v = std::uint64_t(limb) * 10 + carry;
                limb = std::uint32_t(v);
                carry = v >> 32;
            }
            if (carry) limbs.push_back(std::uint32_t(carry));
        }
        while (limbs.size() > 1 && !limbs.back()) limbs.pop_back();
    }
    bool is_zero() const { return limbs.size() == 1 && limbs[0] == 0; }
    std::uint64_t low64() const {
        return limbs[0] | (limbs.size() > 1 ? std::uint64_t(limbs[1]) << 32 : 0);
    }
    Big& operator+=(const Big& other) {
        limbs.resize(std::max(limbs.size(), other.limbs.size()), 0);
        std::uint64_t carry = 0;
        for (std::size_t i = 0; i < limbs.size(); ++i) {
            const std::uint64_t v = std::uint64_t(limbs[i]) + carry + (i < other.limbs.size() ? other.limbs[i] : 0);
            limbs[i] = std::uint32_t(v);
            carry = v >> 32;
        }
        if (carry) limbs.push_back(std::uint32_t(carry));
        return *this;
    }
    bool operator==(const Big& other) const { return limbs == other.limbs; }
};

struct Entry {
    std::uint64_t residue;
    std::uint32_t mask;
    std::uint32_t count;
};

int main() {
    try {
        const auto started = std::chrono::steady_clock::now();
        unsigned n, k;
        std::string decimal;
        if (!(std::cin >> n >> k >> decimal)) throw std::runtime_error("invalid input header");
        // This guard is an implementation resource contract, not a solvability claim.
        if (n > 46 || k > n) throw std::runtime_error("supports 0 <= k <= n <= 46");
        Big target(decimal);
        std::vector<Big> weights;
        std::vector<std::uint64_t> low;
        for (unsigned i = 0; i < n; ++i) {
            if (!(std::cin >> decimal)) throw std::runtime_error("missing weight");
            Big w(decimal);
            if (w.is_zero()) throw std::runtime_error("weights must be positive");
            weights.push_back(w);
            low.push_back(w.low64());
        }
        const unsigned nl = n / 2, nr = n - nl;
        const std::uint32_t left_size = std::uint32_t(1) << nl;
        const std::uint32_t right_size = std::uint32_t(1) << nr;
        std::vector<Entry> left(left_size);
        left[0] = {0, 0, 0};
        for (std::uint32_t mask = 1; mask < left_size; ++mask) {
            const unsigned bit = std::countr_zero(mask);
            const auto parent = mask & (mask - 1);
            left[mask] = {left[parent].residue + low[bit], mask, left[parent].count + 1};
        }
        std::sort(left.begin(), left.end(), [](const Entry& a, const Entry& b) {
            return a.residue < b.residue || (a.residue == b.residue && a.count < b.count);
        });
        const auto target_low = target.low64();
        std::uint32_t previous_gray = 0;
        std::uint64_t right_residue = 0, modular_candidates = 0, full_sum_rejections = 0;
        unsigned right_count = 0;
        for (std::uint32_t step = 0; step < right_size; ++step) {
            const std::uint32_t gray = step ^ (step >> 1);
            if (step) {
                const auto changed = gray ^ previous_gray;
                const unsigned bit = std::countr_zero(changed);
                if (gray & changed) {
                    right_residue += low[nl + bit];
                    ++right_count;
                } else {
                    right_residue -= low[nl + bit];
                    --right_count;
                }
            }
            previous_gray = gray;
            if (right_count > k || k - right_count > nl) continue;
            const auto wanted_residue = target_low - right_residue;
            const auto wanted_count = k - right_count;
            const Entry key = {wanted_residue, 0, wanted_count};
            auto it = std::lower_bound(left.begin(), left.end(), key,
                [](const Entry& a, const Entry& b) {
                    return a.residue < b.residue || (a.residue == b.residue && a.count < b.count);
                });
            for (; it != left.end() && it->residue == wanted_residue && it->count == wanted_count; ++it) {
                ++modular_candidates;
                Big sum;
                for (unsigned i = 0; i < nl; ++i) if ((it->mask >> i) & 1) sum += weights[i];
                for (unsigned i = 0; i < nr; ++i) if ((gray >> i) & 1) sum += weights[nl + i];
                if (sum != target) { ++full_sum_rejections; continue; }
                std::cout << "{\"indices\":[";
                bool first = true;
                for (unsigned i = 0; i < n; ++i) {
                    const bool selected = i < nl ? ((it->mask >> i) & 1) : ((gray >> (i - nl)) & 1);
                    if (selected) {
                        if (!first) std::cout << ',';
                        std::cout << i + 1;
                        first = false;
                    }
                }
                std::cout << "]}\n";
                const double elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now()-started).count();
                std::cerr << "{\"status\":\"solved\",\"left_subsets\":" << left_size
                          << ",\"right_subsets_visited\":" << step + 1
                          << ",\"modular_candidates\":" << modular_candidates
                          << ",\"full_sum_rejections\":" << full_sum_rejections
                          << ",\"algorithm_seconds\":" << elapsed << "}\n";
                return 0;
            }
        }
        std::cerr << "{\"status\":\"no_solution\",\"left_subsets\":" << left_size
                  << ",\"right_subsets_visited\":" << right_size
                  << ",\"modular_candidates\":" << modular_candidates
                  << ",\"full_sum_rejections\":" << full_sum_rejections << "}\n";
        return 2;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 3;
    }
}
