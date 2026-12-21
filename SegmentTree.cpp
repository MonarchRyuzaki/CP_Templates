#include <bits/stdc++.h>
using namespace std;

// 1-indexed Segment Tree (point update, range query)
//   idx         = current tree box index (root = 1; children: left(idx), right(idx))
//   [low, high] = array slice covered by box idx
//   val[idx]    = merged answer for a[low..high]
//
// Usage:
//   SegmentTree seg(n, arr, 0LL, plus<>{});
//   SegmentTree seg(n, arr, LLONG_MAX, [](int a, int b) { return min(a, b); });
//   seg.findFirst([&](int mx) { return mx >= x; });  // max tree; returns 0 if none
template <typename Merge>
class SegmentTree {
    int n;
    vector<int> val;
    int identity;
    Merge merge;

    static int left(int idx) { return 2 * idx; }
    static int right(int idx) { return 2 * idx + 1; }

    void pull(int idx) {
        val[idx] = merge(val[left(idx)], val[right(idx)]);
    }

    void build(int idx, int low, int high, const vector<int> &a) {
        if (low == high) {
            val[idx] = a[low];
            return;
        }
        int mid = midpoint(low, high);
        build(left(idx), low, mid, a);
        build(right(idx), mid + 1, high, a);
        pull(idx);
    }

    void update(int idx, int low, int high, int pos, int newVal) {
        if (low == high) {
            val[idx] = newVal;
            return;
        }
        int mid = midpoint(low, high);
        if (pos <= mid) update(left(idx), low, mid, pos, newVal);
        else update(right(idx), mid + 1, high, pos, newVal);
        pull(idx);
    }

    int query(int idx, int low, int high, int ql, int qr) const {
        if (qr < low || ql > high) return identity;
        if (ql <= low && high <= qr) return val[idx];
        int mid = midpoint(low, high);
        return merge(query(left(idx), low, mid, ql, qr),
                     query(right(idx), mid + 1, high, ql, qr));
    }

    template <typename Pred>
    int findFirst(int idx, int low, int high, Pred &pred) const {
        if (!pred(val[idx])) return 0;
        if (low == high) return low;
        int mid = midpoint(low, high);
        int res = findFirst(left(idx), low, mid, pred);
        if (res != 0) return res;
        return findFirst(right(idx), mid + 1, high, pred);
    }

public:
    // a is 1-indexed: a[1..n]
    SegmentTree(int n, const vector<int> &a, int identity, Merge merge)
        : n(n), val(4 * n + 4, identity), identity(identity), merge(move(merge)) {
        build(1, 1, n, a);
    }

    void update(int pos, int newVal) { update(1, 1, n, pos, newVal); }
    int query(int ql, int qr) const { return query(1, 1, n, ql, qr); }
    // First index in [1..n] where pred(val) is true (monotone node predicate, e.g. max >= x); 0 if none
    template <typename Pred>
    int findFirst(Pred pred) const { return findFirst(1, 1, n, pred); }
};
