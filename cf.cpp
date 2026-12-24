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
 
void solve() {
    cin >> l >> r;
    int dp[20][2][20][2]; // curr, flag, cnt, started == 0 means started with 0
    auto f = [&](int curr, int flag, int prev, int started, string &up, auto &&f) -> int {
        if (curr == len(up)) {
            return 1;
        } 
        if (dp[curr][flag][prev][started] != -1) {
            return dp[curr][flag][prev][started];
        }
        int lim = (flag) ? 9 : (up[curr] - '0');
        int ans = 0;
        for (int d = 0; d <= lim; d++) {
            if (started == 1 && d != prev) {
                ans += f(curr+1, flag | (d < (up[curr] - '0')), d, started, up, f);
            } else if (started == 0 && d == 0) {
                ans += f(curr+1, flag | (d < (up[curr] - '0')), d, started, up, f);
            } else if (started == 0 && d != prev) {
                ans += f(curr+1, flag | (d < (up[curr] - '0')), d, 1, up, f);
            }
        }
        return dp[curr][flag][prev][started]=ans;
    };
    auto g = [&](int x) -> int {
        if (x < 0) return 0;
        string rx = to_string(x);
        memset(dp, -1, sizeof(dp));
        return f(0, 0, 0, 0, rx, f);
    };
    cout << g(r) - g(l-1) << endl;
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