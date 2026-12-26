#include <bits/stdc++.h>
using namespace std;

// Modular combinatorics (prime mod, default 1e9 + 7)
// Usage:
//   Comb comb(n + m);
//   comb.nCr(n, r);
//   comb.nCr(n + m - 1, m);  // Stars & Bars: m identical items into n distinct bins (>= 0 each)
class Comb {
    long long mod;

    long long modPow(long long base, long long exp) const {
        long long res = 1;
        base %= mod;
        while (exp > 0) {
            if (exp & 1) res = res * base % mod;
            base = base * base % mod;
            exp >>= 1;
        }
        return res;
    }

public:
    vector<long long> fact, ifact;

    explicit Comb(int maxN, long long mod = 1'000'000'007LL)
        : mod(mod), fact(maxN + 1, 1), ifact(maxN + 1, 1) {
        for (int i = 1; i <= maxN; i++) {
            fact[i] = fact[i - 1] * i % mod;
        }
        ifact[maxN] = modPow(fact[maxN], mod - 2);
        for (int i = maxN - 1; i >= 0; i--) {
            ifact[i] = ifact[i + 1] * (i + 1) % mod;
        }
    }

    long long nCr(int n, int r) const {
        if (r < 0 || r > n) return 0;
        return fact[n] * ifact[r] % mod * ifact[n - r] % mod;
    }

    long long nPr(int n, int r) const {
        if (r < 0 || r > n) return 0;
        return fact[n] * ifact[n - r] % mod;
    }
};
