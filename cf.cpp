#include <bits/stdc++.h>
#include <ext/pb_ds/assoc_container.hpp>
#include <ext/pb_ds/tree_policy.hpp>
using namespace std;
using namespace __gnu_pbds;
typedef tree<pair<int, int>, null_type, less<pair<int, int>>, rb_tree_tag, tree_order_statistics_node_update> oset;
// *find_by_order(k) -> kth element
// order_of_key(x) -> number of element less than x
#define MOD 1000000007
// #define MOD 998244353
#define INF 1e18
#define int long long
#define pb push_back
#define ppb pop_back
#define pf push_front
#define ppf pop_front
#define pii pair<int, int>
#define all(x) x.begin(), x.end()
#define mii map<int, int>
#define vi vector<int>
#define vs vector<string>
#define sz(a) (int)a.size()
#define vvi vector<vector<int>>
#define vvvi vector<vector<vector<int>>>
#define vvpii vector<vector<pii>>
#define set_bits __builtin_popcountll
#define vpii vector<pii>
#define vd vector<double>
#define vvd vector<vector<double>>
#define ff first
#define ss second
#ifndef ONLINE_JUDGE
#include "debug.cpp"
#else
#define debug(...)
#define debugArr(...)
#endif
#ifdef __SIZEOF_INT128__
using i128 = __int128_t;
using u128 = __uint128_t;
istream &operator>>(istream &is, i128 &x) {
    string s;
    is >> s;
    bool neg = !s.empty() && s[0] == '-';
    u128 v = 0;
    for (size_t i = neg; i < s.size(); i++) v = v * 10 + (s[i] - '0');
    x = neg ? (i128)(0 - v) : (i128)v;
    return is;
}
ostream &operator<<(ostream &os, i128 x) {
    if (x == 0) return os << '0';
    u128 v = x < 0 ? (os << '-', -(u128)x) : (u128)x;
    string s;
    while (v) {
        s += char('0' + v % 10);
        v /= 10;
    }
    reverse(s.begin(), s.end());
    return os << s;
}
#else
using i128 = long long;
using u128 = unsigned long long;
#endif
template <typename C>
auto sum(const C &c) {
    using T = decay_t<decltype(*begin(c))>;
    if constexpr (is_floating_point_v<T>) {
        T res = 0;
        for (const auto &v : c) res += v;
        return res;
    } else {
        i128 res = 0;
        for (const auto &v : c) res += v;
        return res;
    }
}
inline int bit(int i) { return 1LL << i; }
[[nodiscard]] inline int get_bit(int x, int i) { return (x >> i) & 1; }
[[nodiscard]] inline int set_bit(int x, int i) { return x | (1LL << i); }
[[nodiscard]] inline int clear_bit(int x, int i) { return x & ~(1LL << i); }
[[nodiscard]] inline int toggle_bit(int x, int i) { return x ^ (1LL << i); }

mt19937 rng(chrono::steady_clock::now().time_since_epoch().count());
int gcd(int a, int b) {
    if (b > a) {
        return gcd(b, a);
    }
    if (b == 0) {
        return a;
    }
    return gcd(b, a % b);
}
int expo(int a, int b, int mod = INF) {
    int res = 1;
    while (b > 0) {
        if (b & 1) res = (res * a) % mod;
        a = (a * a) % mod;
        b = b >> 1;
    }
    return res;
}
int getRandomNumber(int l, int r) { return uniform_int_distribution<int>(l, r)(rng); }
int mulinv(int a, int b) { return expo(a, b - 2, b); }
int mod_add(int a, int b, int m) {
    a = a % m;
    b = b % m;
    return (((a + b) % m) + m) % m;
}
int mod_mul(int a, int b, int m) {
    a = a % m;
    b = b % m;
    return (((a * b) % m) + m) % m;
}
int mod_sub(int a, int b, int m) {
    a = a % m;
    b = b % m;
    return (((a - b) % m) + m) % m;
}
int mod_div(int a, int b, int m) {
    a = a % m;
    b = b % m;
    return (mod_mul(a, mulinv(b, m), m) + m) % m;
}
int phin(int n) {
    int number = n;
    if (n % 2 == 0) {
        number /= 2;
        while (n % 2 == 0) n /= 2;
    }
    for (int i = 3; i <= sqrt(n); i += 2) {
        if (n % i == 0) {
            while (n % i == 0) n /= i;
            number = (number / i * (i - 1));
        }
    }
    if (n > 1) number = (number / n * (n - 1));
    return number;
} // O(sqrt(N))
vi sieve(int n) {
    static vi arr(n + 1);
    for (int i = 0; i <= n; i++) arr[i] = i;
    vector<int> vect;
    for (int i = 2; i <= n; i++)
        if (arr[i] == i) {
            vect.push_back(i);
            for (int j = 2 * i; j <= n; j += i) arr[j] = i;
        }
    return arr;
}
vi phi_1_to_n(int n) {
    vi phi(n + 1);
    for (int i = 0; i <= n; i++) phi[i] = i;
    for (int i = 2; i <= n; i++)
        if (phi[i] == i) {
            for (int j = i; j <= n; j += i) phi[j] -= phi[j] / i;
        }
    return phi;
}
void yes() { cout << "YES" << endl; }
void no() { cout << "NO" << endl; }
// struct Comp {
//     bool operator()(const int &a, const int &b) const {
//         return a > b;
//     }
// };
int u, v, w, n, m, q, k, r, x, l, h, y, ans = 0, N = 3e5 + 1;
string s, t, p;
vi a(N), b(N);
//        N   E  S  W
vi dx = {-1, 0, 1, 0};
vi dy = {0, 1, 0, -1};
int lim = 2e5;
int dp[210][210][210];
int ex[210][210];

vector<int> bothNeighbour(int u, int v, map<int, vi> &adj, const set<int> &vis) {
    vector<int> ans;
    for (auto it : adj[u]) {
        if (vis.contains(it)) continue;
        for (auto x : adj[v]) {
            if (it == x) {
                ans.push_back(it);
                break;
            }
        }
    }
    for (auto it : adj[u]) {
        if (vis.contains(it) || (!ans.empty() && ans.back() == it)) continue;
        ans.push_back(it);
    }
    return ans;
}

vector<vector<int>> constructGridLayout(map<int, vi> &adj) {
    int n = sz(adj);
    if (n == 1) return {{adj.begin()->ff}};

    int node = -1;
    for (const auto &[u, nbrs] : adj) {
        if (sz(nbrs) == 1) {
            node = u;
            break;
        }
    }
    set<int> vis;
    if (node != -1) {
        vector<vector<int>> grid(1);
        grid[0].push_back(node);
        vis.insert(node);
        while (sz(grid[0]) < n) {
            int nxt = grid[0].back();
            for (auto x : adj[nxt]) {
                if (vis.contains(x)) continue;
                grid[0].push_back(x);
                vis.insert(x);
            }
        }
        return grid;
    } // deg 1
    for (const auto &[u, nbrs] : adj) {
        if (sz(nbrs) == 2) {
            node = u;
            break;
        }
    }
    vector<int> r0 = {node, adj[node][0]}, r1 = {adj[node][1]};
    vis.insert(node);
    vis.insert(adj[node][0]);
    vis.insert(adj[node][1]);
    while (true) {
        int cur = r0.back();
        int below = r1.back();
        vector<int> nei = bothNeighbour(cur, below, adj, vis);
        r1.push_back(nei[0]);
        vis.insert(nei[0]);
        if (nei.size() == 1) {
            break;
        }
        r0.push_back(nei[1]);
        vis.insert(nei[1]);
    }
    vector<vector<int>> grid = {r0, r1};
    int placed = 2 * sz(r0);
    while (placed < n) {
        vector<int> r2;
        for (auto it : grid.back()) {
            for (auto x : adj[it]) {
                if (vis.contains(x)) continue;
                r2.push_back(x);
                vis.insert(x);
            }
        }
        grid.push_back(r2);
        placed += sz(r2);
    }
    return grid;
}

map<int, vi> parse_adj() {
    map<int, vi> adj;
    string line;
    while (getline(cin, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;

        auto dash = line.find('-');
        if (dash == string::npos) continue;

        int u = stoll(line.substr(0, dash));
        stringstream ss(line.substr(dash + 1));
        string tok;
        while (getline(ss, tok, ',')) {
            if (tok.empty()) continue;
            int v = stoll(tok);
            adj[u].pb(v);
            adj[v].pb(u);
        }
    }
    for (auto &[u, nbrs] : adj) {
        sort(all(nbrs));
        nbrs.erase(unique(all(nbrs)), nbrs.end());
    }
    return adj;
}

void solve() {
    auto adj = parse_adj();
    auto grid = constructGridLayout(adj);
    int n = sz(grid), m = sz(grid[0]);

    map<int, pii> pos;
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) {
            pos[grid[i][j]] = {i, j};
        }
    }

    // Target coordinates for lights 1, 2, 3 (sample uses {11,20}, {10,22}, {12,20})
    vpii new_pos = {{}, {47, 30}, {29, 59}, {56, 35}};

    auto map_pt = [&](pii u, pii v, int id) -> pii {
        int dr = pos[id].ff - pos[1].ff;
        int dc = pos[id].ss - pos[1].ss;
        return {
            new_pos[1].ff + dr * u.ff + dc * v.ff,
            new_pos[1].ss + dr * u.ss + dc * v.ss,
        };
    };

    vector<pii> dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    pii ans = {-1, -1};
    for (pii u : dirs) {
        for (pii v : dirs) {
            if (u.ff * v.ff + u.ss * v.ss != 0) continue; // must be perpendicular
            if (map_pt(u, v, 2) == new_pos[2] && map_pt(u, v, 3) == new_pos[3]) {
                debug(u, v);
                if (pos.contains(2026)) {
                    ans = map_pt(u, v, 2026);
                }
                break;
            }
        }
    }

    cout << "Part 1: " << grid[n / 2][m / 2] << endl;
    cout << "Part 2: " << ans.ff << "," << ans.ss << endl;
}

signed main() {
#ifdef ONLINEJUDGE
    clock_t tStart = clock();
    freopen("input.txt", "r", stdin);
    freopen("output.txt", "w", stdout);
#endif
    // freopen("div7.in", "r", stdin);
    // freopen("div7.out", "w", stdout);
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    cout.tie(NULL);
    cout << fixed << setprecision(15);
    // pre();
    // int t;
    // cin >> t;
    int t = 1;
    while (t--) {
        solve();
    }
#ifdef ONLINEJUDGE
    fprintf(stderr, "\n>> Runtime: %.10fs\n", (double)(clock() - tStart) / CLOCKS_PER_SEC);
#endif
}
