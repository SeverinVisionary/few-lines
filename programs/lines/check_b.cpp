// check_b FILE...    Second check of a drawing on few lines, in whole numbers, by other means than check_a.py.
// 1. Two edges without common end: solve for the crossing point of their lines and see whether it is on both edges (parallel edges: compare along the line).
//    Two edges with a common end must not leave it in the same direction.   2. Each edge: some line of the list holds both ends.
// 3. The picture is the solid: go around every region of the drawing by turning left at each corner. The icosahedron has 20 regions with 3 edges and
//    5 edges at each corner; the dodecahedron has 12 regions with 5 edges and 3 edges at each corner; the drawing is connected. No other graphs do this.
#include <algorithm>
#include <array>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std; typedef __int128 I; struct Q { I x, y, d; };                    // the point (x/d, y/d), d > 0
static I gcd128(I a, I b) { while (b) { I c = a % b; a = b; b = c; } return a; }
struct V { I x, y; };                                                               // a direction, up to a positive factor
static V dir(Q a, Q b) { I x = b.x * a.d - a.x * b.d, y = b.y * a.d - a.y * b.d, g = gcd128(x < 0 ? -x : x, y < 0 ? -y : y); if (!g) return {0, 0}; return {x / g, y / g}; }
static I cross(V a, V b) { return a.x * b.y - a.y * b.x; }
static bool same(Q a, Q b) { return a.x * b.d == b.x * a.d && a.y * b.d == b.y * a.d; }
static bool between(Q p, Q a, Q b) {                                                // p on the closed segment ab
  V u = dir(a, p), v = dir(p, b); if ((!u.x && !u.y) || (!v.x && !v.y)) return true; return !cross(u, v) && u.x * v.x + u.y * v.y > 0; }
static bool meet(Q a, Q b, Q c, Q d) {                                              // do the closed segments ab and cd meet?
  I p = a.y * b.d - b.y * a.d, q = b.x * a.d - a.x * b.d, r = a.x * b.y - b.x * a.y; // line through a and b: p x + q y + r = 0
  I s = c.y * d.d - d.y * c.d, t = d.x * c.d - c.x * d.d, w = c.x * d.y - d.x * c.y;
  Q z{q * w - t * r, r * s - w * p, p * t - s * q}; if (z.d < 0) z = {-z.x, -z.y, -z.d};
  if (z.d) { I g = gcd128(gcd128(z.x < 0 ? -z.x : z.x, z.y < 0 ? -z.y : z.y), z.d); z = {z.x / g, z.y / g, z.d / g}; return between(z, a, b) && between(z, c, d); }
  return between(a, c, d) || between(b, c, d) || between(c, a, b) || between(d, a, b); }
static void frac(const string& s, long long& n, long long& d) { size_t k = s.find('/'); n = stoll(s.substr(0, k)); d = k == string::npos ? 1 : stoll(s.substr(k + 1)); }
static string check(const char* f, string& info) {
  ifstream in(f); string l, solid; vector<Q> P; vector<array<long long, 3>> L; vector<pair<int, int>> E;
  while (getline(in, l)) { istringstream s(l); string w, a, b; s >> w; if (w == "solid") s >> solid; int k;
    if (w == "line") { array<long long, 3> z; s >> k >> z[0] >> z[1] >> z[2]; L.push_back(z); }
    if (w == "point") { long long n, d, m, e; s >> k >> a >> b; frac(a, n, d); frac(b, m, e); if (d <= 0 || e <= 0) return "bad number"; P.push_back({(I)n * e, (I)m * d, (I)d * e}); }
    if (w == "edge") { int u, v; s >> u >> v; E.push_back({u - 1, v - 1}); } }
  int n = P.size(), corners = 3, at = 5, size = 20; if (solid == "dodecahedron") corners = 5, at = 3, size = 12; else if (solid != "icosahedron") return "unknown solid";
  info = solid + ", " + to_string(L.size()) + " lines"; vector<vector<int>> nb(n);
  for (auto& e : E) { if (e.first < 0 || e.second < 0 || e.first >= n || e.second >= n || e.first == e.second) return "bad edge"; nb[e.first].push_back(e.second); nb[e.second].push_back(e.first); }
  for (int i = 0; i < n; i++) for (int j = 0; j < i; j++) if (same(P[i], P[j])) return "two points are equal";
  for (auto& e : E) { bool ok = false; for (auto& z : L) { auto on = [&](Q p) { return z[0] * p.x + z[1] * p.y == z[2] * p.d; }; ok |= (z[0] || z[1]) && on(P[e.first]) && on(P[e.second]); } if (!ok) return "an edge is on no line"; }
  for (size_t i = 0; i < E.size(); i++) for (size_t j = 0; j < i; j++) { int a = E[i].first, b = E[i].second, c = E[j].first, d = E[j].second;
    if (a == d || b == c) swap(c, d); if (b == d) swap(a, b), swap(c, d);
    if (a == c) { if (b == d) return "an edge twice"; V u = dir(P[a], P[b]), v = dir(P[a], P[d]); if (!cross(u, v) && u.x * v.x + u.y * v.y > 0) return "two edges overlap"; }
    else if (meet(P[a], P[b], P[c], P[d])) return "two edges meet"; }
  for (int v = 0; v < n; v++) { if ((int)nb[v].size() != at) return "wrong number of edges at a corner";              // neighbours in the order of their directions
    auto half = [](V u) { return u.y > 0 || (u.y == 0 && u.x > 0) ? 0 : 1; };
    sort(nb[v].begin(), nb[v].end(), [&](int a, int b) { V u = dir(P[v], P[a]), w = dir(P[v], P[b]); return half(u) != half(w) ? half(u) < half(w) : cross(u, w) > 0; }); }
  set<pair<int, int>> seen; int regions = 0;
  for (int v = 0; v < n; v++) for (int w : nb[v]) { int a = v, b = w, k = 0; if (seen.count({a, b})) continue;
    while (seen.insert({a, b}).second) { auto it = find(nb[b].begin(), nb[b].end(), a); int c = it == nb[b].begin() ? nb[b].back() : *(it - 1); a = b; b = c; k++; }
    regions++; if (k != corners) return "a region with a wrong number of edges"; }
  vector<int> todo{0}, met(n); met[0] = 1; for (size_t i = 0; i < todo.size(); i++) for (int w : nb[todo[i]]) if (!met[w]) met[w] = 1, todo.push_back(w);
  if ((int)todo.size() != n) return "not connected"; return regions == size ? "OK" : "wrong number of regions"; }
int main(int c, char** a) { int bad = 0; for (int i = 1; i < c; i++) { string info, r = check(a[i], info); printf("%s: %s: %s\n", a[i], info.c_str(), r.c_str()); bad += r != "OK"; } return bad != 0; }
