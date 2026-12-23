#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iostream>
#include <vector>

struct Interval {
    double lo, hi;
    double width() const { return hi - lo; }
    double midpoint() const { return (lo + hi) / 2; }
};
using Box = std::array<Interval, 3>;
using Pair = std::array<double,2>;
struct TimeSample { double value; std::array<Pair,3> coefficients; };
struct Node { int sample, sign; };
std::vector<TimeSample> times;
std::vector<Node> tree;
const double peak_bound = 2.039103;
const std::array<double,3> center = {-0.08737926, -0.25431830, 0.18262326};
double radius;
int depth_limit;
long long nodes, witnesses, locals, unresolved;
int max_depth;
std::ofstream frontier;

Pair chart(double l, double h) {
    return {(1-l*h)/(1+l*h), (l+h)/(1+l*h)};
}

void visit(const Box &box, int flip, int depth) {
    ++nodes;
    max_depth = std::max(max_depth, depth);
    bool local = flip == -1;
    for (int j=0; j<3; ++j) {
        local &= box[j].lo >= center[j]-radius && box[j].hi <= center[j]+radius;
    }
    if (local) { ++locals; tree.push_back({-1,0}); return; }
    if (depth >= 3) {
        std::array<std::array<Pair,3>,3> control;
        for (int j=0; j<3; ++j) {
            const auto [l,h] = box[j];
            control[j] = {chart(l,l), chart(l,h), chart(h,h)};
            if (j==2) for (auto &p:control[j]) for (auto &x:p) x *= flip;
        }
        for (unsigned i=0; i<times.size(); ++i) {
            const auto &sample=times[i];
            double lower=sample.value, upper=sample.value;
            for (int j=0; j<3; ++j) {
                double low=10, high=-10;
                for (const auto &p:control[j]) {
                    const auto &c=sample.coefficients[j];
                    double value=p[0]*c[0]+p[1]*c[1];
                    low=std::min(low,value);
                    high=std::max(high,value);
                }
                lower+=low;
                upper+=high;
            }
            if (lower>peak_bound+1e-10 || upper<-peak_bound-1e-10) {
                ++witnesses;
                tree.push_back({int(i),lower>peak_bound?1:-1});
                return;
            }
        }
    }
    if (depth==depth_limit) {
        ++unresolved;
        frontier << flip;
        for (auto bounds:box) frontier << ' ' << bounds.lo << ' ' << bounds.hi;
        frontier << '\n';
        return;
    }
    tree.push_back({-2,0});
    Box child=box;
    int axis=depth%3;
    child[axis].hi=box[axis].midpoint();
    visit(child,flip,depth+1);
    child=box;
    child[axis].lo=box[axis].midpoint();
    visit(child,flip,depth+1);
}

void add(double z) {
    const auto [c,s] = chart(z,z);
    double s2=2*c*s, c2=c*c-s*s;
    double s3=c*s2+s*c2, c3=c*c2-s*s2;
    double s4=2*c2*s2, c4=c2*c2-s2*s2;
    times.push_back({s, {{{-s2,-c2},{-c3,s3},{s4,c4}}}});
}

int main(int argc,char **argv) {
    if (argc!=6) return 1;
    radius=std::stod(argv[1]);
    depth_limit=std::stoi(argv[2]);
    int grid=std::stoi(argv[3]);
    for (double z:{0.14577093,0.68287861,4.67896281,-1.08727513}) add(z);
    for (int k=-grid;k<=grid;++k) add(double(k)/grid);
    for (int k=-grid+1;k<grid;++k) if (k) add(double(grid)/k);
    frontier.open(argv[4]);
    frontier.precision(17);
    std::ofstream certificate(argv[5]);
    for (int flip : {-1,1}) {
        nodes=witnesses=locals=unresolved=max_depth=0;
        tree.clear();
        visit({{{-1,1},{-1,1},{-1,1}}},flip,0);
        std::cout << flip << ' ' << nodes << ' ' << witnesses << ' ' << locals << ' ' << unresolved << ' ' << max_depth << '\n';
        if (!unresolved)
            for (auto n:tree) certificate << n.sample << ' ' << n.sign << '\n';
    }
}
