#include <bits/stdc++.h>
using namespace std;

// Flat vector-based Binary Trie (no new/delete, supports [0, 2^BITS - 1])
// Usage: BinaryTrie bt;       // default 31 bits (up to 2^31 - 1, covers 1e9)
//        BinaryTrie bt(60);   // for long long values up to 2^60 - 1
class BinaryTrie {
    int BITS;
    vector<array<int, 2>> ch;
    vector<int> cnt;

    int newNode() {
        ch.push_back({-1, -1});
        cnt.push_back(0);
        return (int)ch.size() - 1;
    }

public:
    BinaryTrie(int bits = 31) : BITS(bits) {
        newNode(); // root = 0
    }

    void insert(long long x) {
        int curr = 0;
        cnt[0]++;
        for (int i = BITS - 1; i >= 0; --i) {
            int bit = (x >> i) & 1;
            if (ch[curr][bit] == -1) {
                int nxt = newNode();
                ch[curr][bit] = nxt;
            }
            curr = ch[curr][bit];
            cnt[curr]++;
        }
    }

    bool search(long long x) const {
        int curr = 0;
        for (int i = BITS - 1; i >= 0; --i) {
            int bit = (x >> i) & 1;
            int nxt = ch[curr][bit];
            if (nxt == -1 || cnt[nxt] == 0) return false;
            curr = nxt;
        }
        return cnt[curr] > 0;
    }

    void erase(long long x) {
        if (!search(x)) return;
        int curr = 0;
        cnt[0]--;
        for (int i = BITS - 1; i >= 0; --i) {
            curr = ch[curr][(x >> i) & 1];
            cnt[curr]--;
        }
    }

    long long maxXor(long long x) const {
        if (cnt[0] == 0) return 0;
        long long res = 0;
        int curr = 0;
        for (int i = BITS - 1; i >= 0; --i) {
            int bit = (x >> i) & 1;
            int want = bit ^ 1;
            if (ch[curr][want] != -1 && cnt[ch[curr][want]] > 0) {
                res |= (1LL << i);
                curr = ch[curr][want];
            } else {
                curr = ch[curr][bit];
            }
        }
        return res;
    }
};
