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
#define INF LLONG_MAX
#define NINF LLONG_MIN
#define int long long
#define endl '\n'
#define pb push_back
#define ppb pop_back
#define pf push_front
#define ppf pop_front
#define pii pair<int, int>
#define all(x) x.begin(), x.end()
#define all1(x) (x).begin() + 1, (x).end()
#define mii map<int, int>
#define vi vector<int>
#define vs vector<string>
#define sz(a) (int)a.size()
#define len(a) sz(a)
#define vvi vector<vector<int>>
#define vvvi vector<vector<vector<int>>>
#define vvpii vector<vector<pii>>
#define cnt_bits __builtin_popcountll
#define vpii vector<pii>
template <size_t K>
using ai = array<int, K>;
template <typename T>
using minpq = priority_queue<T, vector<T>, greater<T>>;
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
//        U   R  D  L
vi dx = {0, -1, 0, 1, 0};
vi dy = {0, 0, 1, 0, -1};
const string DIR = "#URDL";
bool ok(int row, int col, int base = 0, int rows = n, int cols = m) {
    return row >= base && row < rows + base && col >= base && col < cols + base;
}
int lim = 2e5;

// Binary Search
// STL
// Greedy
// DP
// Graph (BFS, DFS, Shortest Path - Dijsktra, DisjointSet, LCA, Diameter, Rerooting)
// Bitmask DP
// Segment Tree (Coordinate compression + using the values as index and getting sum/max as query)
// Number Theory (gcd(x,y) = gcd(x-y, y))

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

void solve() {
    cin >> n >> m;
    vi a(n+1);
    for (int i = 1; i <= n; i++) {
        cin >> a[i];
    }
    LazySegmentTree st(n, a);
    for (int i = 1; i <= m; i++) {
        cin >> x >> l >> r;
        if (x == 1) {
            cin >> v;
            st.rangeAdd(l, r, v);
        } else if (x == 2) {
            cin >> v;
            st.rangeSet(l, r, v);
        } else {
            cout << st.query(l, r) << endl;
        }
    }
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
    int t = 1;
    // cin >> t;
    while (t--) {
        solve();
    }
    // int t = 1; while (t--) { solve();    }
#ifdef ONLINEJUDGE
    fprintf(stderr, "\n>> Runtime: %.10fs\n", (double)(clock() - tStart) / CLOCKS_PER_SEC);
#endif
}