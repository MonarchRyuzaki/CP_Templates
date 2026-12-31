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

vector<int> countSmaller(vector<int>& a) {
    int n = a.size();
    auto newIdx = [&](int x) -> int {
        return x+10000;
    };
    int m = 1e5;
    vi freq(m);
    SegmentTree st(m, freq, 0, [](int a, int b){
        return a+b;
    });
    vi ans;
    for (int i = n-1; i >= 0; i--) {
        ans.pb(st.query(0, newIdx(a[i]-1)));
        int cur = st.query(newIdx(a[i]), newIdx(a[i]));
        st.update(newIdx(a[i]), cur+1);
    }
    reverse(ans.begin(), ans.end());
    return ans;
}

void solve() {
    cin >> n;
    vi a(n);
    for (int i = 0; i < n; i++) {
        cin >> a[i];
    }
    vi ans = countSmaller(a);
    for (auto it: ans) {
        cout << it << " ";
    }
    cout << endl;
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