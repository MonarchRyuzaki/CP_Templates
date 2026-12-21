#include <bits/stdc++.h>
using namespace std;

// 1-indexed iterative-free Segment Tree (point update, range query)
// Usage:
//   SegmentTree seg(n, arr, 0LL, plus<>{});
//   SegmentTree seg(n, arr, LLONG_MAX, [](int a, int b) { return min(a, b); });
template <typename Merge>
class SegmentTree {
    int size;
    vector<int> tree;
    int identity;
    Merge merge;

    void build(int node, int start, int end, const vector<int> &values) {
        if (start == end) {
            tree[node] = values[start];
            return;
        }
        int mid = midpoint(start, end);
        build(2 * node, start, mid, values);
        build(2 * node + 1, mid + 1, end, values);
        tree[node] = merge(tree[2 * node], tree[2 * node + 1]);
    }

    void update(int node, int start, int end, int pos, int newVal) {
        if (start == end) {
            tree[node] = newVal;
            return;
        }
        int mid = midpoint(start, end);
        if (pos <= mid) update(2 * node, start, mid, pos, newVal);
        else update(2 * node + 1, mid + 1, end, pos, newVal);
        tree[node] = merge(tree[2 * node], tree[2 * node + 1]);
    }

    int query(int node, int start, int end, int ql, int qr) const {
        if (qr < start || ql > end) return identity;
        if (ql <= start && end <= qr) return tree[node];
        int mid = midpoint(start, end);
        return merge(query(2 * node, start, mid, ql, qr),
                     query(2 * node + 1, mid + 1, end, ql, qr));
    }

public:
    // values is 1-indexed: values[1..size]
    SegmentTree(int size, const vector<int> &values, int identity, Merge merge)
        : size(size), tree(4 * size + 4, identity), identity(identity), merge(move(merge)) {
        build(1, 1, size, values);
    }

    void update(int pos, int newVal) { update(1, 1, size, pos, newVal); }
    int query(int ql, int qr) const { return query(1, 1, size, ql, qr); }
};
