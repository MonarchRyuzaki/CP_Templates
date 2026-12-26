#include <bits/stdc++.h>
using namespace std;

// 1-indexed Kosaraju SCC (nodes 1..n)
// Usage:
//   SCC scc(n);
//   scc.addEdge(u, v);
//   scc.build();
//   // comp[u] in [0 .. numComp - 1], topological order:
//   // edge u -> v across SCCs satisfies comp[u] < comp[v] (0 = source side, numComp - 1 = sink side)
//   // For 2-SAT: impossible iff comp[+x] == comp[-x]; else pick x = (comp[+x] > comp[-x])
class SCC {
    int n;
    vector<vector<int>> adj, rev;
    vector<int> order;
    vector<char> vis;

    void dfsOrder(int u) {
        vis[u] = 1;
        for (int v : adj[u]) {
            if (!vis[v]) dfsOrder(v);
        }
        order.push_back(u);
    }

    void dfsComp(int u, int cid) {
        comp[u] = cid;
        sccs[cid].push_back(u);
        for (int v : rev[u]) {
            if (comp[v] == -1) dfsComp(v, cid);
        }
    }

public:
    int numComp = 0;
    vector<int> comp;
    vector<vector<int>> sccs;

    explicit SCC(int n) : n(n), adj(n + 1), rev(n + 1), vis(n + 1, 0), comp(n + 1, -1) {}

    void addEdge(int u, int v) {
        adj[u].push_back(v);
        rev[v].push_back(u);
    }

    void build() {
        order.clear();
        order.reserve(n);
        vis.assign(n + 1, 0);
        for (int i = 1; i <= n; i++) {
            if (!vis[i]) dfsOrder(i);
        }

        comp.assign(n + 1, -1);
        sccs.clear();
        numComp = 0;
        for (int i = (int)order.size() - 1; i >= 0; i--) {
            int u = order[i];
            if (comp[u] == -1) {
                sccs.emplace_back();
                dfsComp(u, numComp++);
            }
        }
    }
};
