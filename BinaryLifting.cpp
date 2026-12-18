#include <bits/stdc++.h>
using namespace std;

// 1-indexed Binary Lifting & LCA (0 = above root)
class BinaryLifting {
    int LOG;
    vector<vector<int>> up;

    void dfs(int u, int p, int d, const vector<vector<int>> &adj) {
        depth[u] = d;
        up[u][0] = p;
        for (int j = 1; j < LOG; j++) {
            up[u][j] = up[up[u][j - 1]][j - 1];
        }
        for (int v : adj[u]) {
            if (v != p) dfs(v, u, d + 1, adj);
        }
    }

public:
    vector<int> depth;

    BinaryLifting(int n, const vector<vector<int>> &adj, int root = 1) {
        LOG = bit_width((unsigned long long)max<int>(1, n)) + 1;
        depth.assign(n + 1, 0);
        up.assign(n + 1, vector<int>(LOG, 0));
        dfs(root, 0, 0, adj);
    }

    int kthParent(int u, int k) const {
        if (k > depth[u]) return 0;
        for (int j = 0; j < LOG; j++) {
            if ((k >> j) & 1) u = up[u][j];
        }
        return u;
    }

    int lca(int u, int v) const {
        if (depth[u] < depth[v]) swap(u, v);
        u = kthParent(u, depth[u] - depth[v]);
        if (u == v) return u;
        for (int j = LOG - 1; j >= 0; j--) {
            if (up[u][j] != up[v][j]) {
                u = up[u][j];
                v = up[v][j];
            }
        }
        return up[u][0];
    }

    int dist(int u, int v) const {
        return depth[u] + depth[v] - 2 * depth[lca(u, v)];
    }
};
