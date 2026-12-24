#include <bits/stdc++.h>
using namespace std;

// Top-down Digit DP template (range [l, r] via g(r) - g(l - 1))
//
// State = (fixed skeleton, problem-specific summary):
//   curr    = digit index being placed next (0 .. up.size() - 1, left to right)
//   flag    = 1 if we already placed a digit strictly < up[i] (free up to 9);
//             0 if still matching the prefix of up (capped at up[curr] - '0')
//   started = (add when leading zeros affect your rule) 1 after first non-zero digit
//   summary = smallest info needed to validate/score the rest (sum, prev, mask, rem, ...)
//
// Rules:
//   - Always memset memo to -1 (never 0, since 0 can be a real answer).
//   - Guard x < 0 in g(x) to handle l = 0 cleanly.
//   - Compare d against (up[curr] - '0'), never the raw char up[curr].
//   - Reset memo inside g(x) whenever the bound string `up` changes.
//   - Example below: Digit Sum (SPOJ PR003004), summary = currSum.

class DigitDP {
    long long memo[20][2][200]; // [curr][flag][currSum]; max 19 digits, max sum 19*9 = 171
    string up;

    long long dfs(int curr, int flag, int currSum) {
        if (curr == (int)up.size()) {
            return currSum;
        }
        long long &res = memo[curr][flag][currSum];
        if (res != -1) return res;

        int lim = flag ? 9 : (up[curr] - '0');
        long long ans = 0;
        for (int d = 0; d <= lim; d++) {
            int nextFlag = flag | (d < (up[curr] - '0'));
            // If leading zeros matter:
            //   int nextStarted = started || (d > 0);
            //   update summary only when nextStarted == 1
            ans += dfs(curr + 1, nextFlag, currSum + d);
        }
        return res = ans;
    }

    long long countUpTo(long long x) {
        if (x < 0) return 0;
        up = to_string(x);
        memset(memo, -1, sizeof(memo));
        return dfs(0, 0, 0);
    }

public:
    long long solveRange(long long l, long long r) {
        return countUpTo(r) - countUpTo(l - 1);
    }
};
