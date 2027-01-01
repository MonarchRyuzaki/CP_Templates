#include <bits/stdc++.h>
using namespace std;

// 1-indexed Lazy Segment Tree (range add, range set, range sum)
//   idx         = current tree box index (root = 1; children: left(idx), right(idx))
//   [low, high] = array slice covered by box idx
//   val[idx]    = true, up-to-date sum for a[low..high]
//   hasSet[idx] = true  => lazy[idx] is a pending set value owed to children
//                 false => lazy[idx] is a pending add value owed to children
//
// Usage:
//   LazySegmentTree st(n, arr);      // arr is 1-indexed: arr[1..n]
//   st.rangeAdd(l, r, v);
//   st.rangeSet(l, r, v);
//   long long s = st.query(l, r);
class LazySegmentTree {
    int n;
    vector<long long> val;
    vector<long long> lazy;
    vector<bool> hasSet;

    static int left(int idx) { return 2 * idx; }
    static int right(int idx) { return 2 * idx + 1; }

    void pull(int idx) {
        val[idx] = val[left(idx)] + val[right(idx)];
    }

    void build(int idx, int low, int high, const vector<long long> &a) {
        if (low == high) {
            val[idx] = a[low];
            return;
        }
        int mid = midpoint(low, high);
        build(left(idx), low, mid, a);
        build(right(idx), mid + 1, high, a);
        pull(idx);
    }

    void applySet(int idx, int low, int high, long long v) {
        val[idx] = v * (high - low + 1);
        lazy[idx] = v;
        hasSet[idx] = true;
    }

    void applyAdd(int idx, int low, int high, long long v) {
        if (hasSet[idx]) {
            // set(S) followed by add(v) == set(S + v)
            applySet(idx, low, high, lazy[idx] + v);
            return;
        }
        val[idx] += v * (high - low + 1);
        lazy[idx] += v;
    }

    void push(int idx, int low, int high) {
        int mid = midpoint(low, high);
        if (hasSet[idx]) {
            applySet(left(idx), low, mid, lazy[idx]);
            applySet(right(idx), mid + 1, high, lazy[idx]);
            hasSet[idx] = false;
            lazy[idx] = 0;
        } else if (lazy[idx] != 0) {
            applyAdd(left(idx), low, mid, lazy[idx]);
            applyAdd(right(idx), mid + 1, high, lazy[idx]);
            lazy[idx] = 0;
        }
    }

    void rangeAdd(int idx, int low, int high, int ql, int qr, long long v) {
        if (qr < low || ql > high) return;
        if (ql <= low && high <= qr) {
            applyAdd(idx, low, high, v);
            return;
        }
        push(idx, low, high);
        int mid = midpoint(low, high);
        rangeAdd(left(idx), low, mid, ql, qr, v);
        rangeAdd(right(idx), mid + 1, high, ql, qr, v);
        pull(idx);
    }

    void rangeSet(int idx, int low, int high, int ql, int qr, long long v) {
        if (qr < low || ql > high) return;
        if (ql <= low && high <= qr) {
            applySet(idx, low, high, v);
            return;
        }
        push(idx, low, high);
        int mid = midpoint(low, high);
        rangeSet(left(idx), low, mid, ql, qr, v);
        rangeSet(right(idx), mid + 1, high, ql, qr, v);
        pull(idx);
    }

    long long query(int idx, int low, int high, int ql, int qr) {
        if (qr < low || ql > high) return 0;
        if (ql <= low && high <= qr) return val[idx];
        push(idx, low, high);
        int mid = midpoint(low, high);
        return query(left(idx), low, mid, ql, qr) +
               query(right(idx), mid + 1, high, ql, qr);
    }

public:
    // a is 1-indexed: a[1..n]
    LazySegmentTree(int n, const vector<long long> &a)
        : n(n), val(4 * n + 4, 0), lazy(4 * n + 4, 0), hasSet(4 * n + 4, false) {
        build(1, 1, n, a);
    }

    void rangeAdd(int ql, int qr, long long v) { rangeAdd(1, 1, n, ql, qr, v); }
    void rangeSet(int ql, int qr, long long v) { rangeSet(1, 1, n, ql, qr, v); }
    long long query(int ql, int qr) { return query(1, 1, n, ql, qr); }
};
