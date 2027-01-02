// Offline check of Lean.h. stdin: lines "clip p.x p.y p.z s0.. s1.. s2.. neck.." (model-space positions from Motion Matching's
// verbose log). Each pose is rebuilt with random bone rotations, limited, and measured again.
#include <cstdio>
#include <cstring>
#include <iostream>
#include <map>
#include <random>
#include <string>
#include <vector>

#include "Lean.h"

int main()
{
	using namespace zen;
	std::mt19937                     rng(7);
	std::uniform_real_distribution<float> u(-1, 1);
	struct Stat { int n = 0; float before = 0, after = 0; double sb = 0, sa = 0; };
	std::map<std::string, Stat> stats;
	int                         fails = 0, n = 0;
	float                       worstErr = 0, worstHip = 0, worstLen = 0;
	std::string                 clip;
	while (std::cin >> clip) {
		Vec m[6]{};  // root, com, s0, s1, s2, neck
		for (int i = 1; i < 6; ++i) std::cin >> m[i].x >> m[i].y >> m[i].z;
		Qs    pose[6]{};
		Spine sp;
		sp.count = 6, sp.base = 1, sp.bend[0] = 2, sp.bend[1] = 3, sp.bend[2] = 4;
		Quat r{ 0, 0, 0, 1 };
		for (int i = 0; i < 6; ++i) {
			sp.chain[i] = i;
			const Vec d = i ? Vec{ m[i].x - m[i - 1].x, m[i].y - m[i - 1].y, m[i].z - m[i - 1].z } : m[0];
			const Vec l = Rotate(Conj(r), d);
			pose[i].t[0] = l.x, pose[i].t[1] = l.y, pose[i].t[2] = l.z;
			Quat  q{ u(rng), u(rng), u(rng), u(rng) };
			float k = std::sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w);
			q = { q.x / k, q.y / k, q.z / k, q.w / k };
			pose[i].q[0] = q.x, pose[i].q[1] = q.y, pose[i].q[2] = q.z, pose[i].q[3] = q.w;
			r = Mul(r, q);
		}
		Qs   orig[6];
		std::memcpy(orig, pose, sizeof pose);
		Walk a, b;
		Forward(pose, sp, a);
		const auto  res = Limit(pose, sp, 25, 40, 1);
		Forward(pose, sp, b);
		const float lean0 = LeanDeg(Trunk(a, sp)), lean1 = LeanDeg(Trunk(b, sp)), want = SoftCap(lean0, 25, 40);
		const Vec   h{ b.pos[1].x - a.pos[1].x, b.pos[1].y - a.pos[1].y, b.pos[1].z - a.pos[1].z };
		worstHip = std::max(worstHip, Length(h));
		for (int i = 0; i < 6; ++i)
			if (std::memcmp(orig[i].t, pose[i].t, 16) || ((i < 2 || i > 4) && std::memcmp(&orig[i], &pose[i], sizeof(Qs)))) ++fails;
		worstErr = std::max(worstErr, std::abs(lean1 - want));
		if (std::abs(lean1 - want) > 0.5f || lean1 > 40.5f || std::abs(res.after - lean1) > 0.05f) ++fails;
		if (lean0 <= 25 && std::memcmp(orig, pose, sizeof pose)) ++fails;
		std::memcpy(pose, orig, sizeof pose);
		Limit(pose, sp, 25, 40, 0);
		if (std::memcmp(orig, pose, sizeof pose)) ++fails;
		auto& s = stats[clip];
		++s.n, s.sb += lean0, s.sa += lean1, s.before = std::max(s.before, lean0), s.after = std::max(s.after, lean1);
		++n;
	}
	for (auto& [c, s] : stats)
		if (s.n > 40) std::printf("%-46s n=%4d mean %2.0f -> %2.0f  max %2.0f -> %2.0f\n", c.c_str(), s.n, s.sb / s.n, s.sa / s.n, s.before, s.after);
	std::printf("%d poses, %d failures, worst target error %.2f deg, hip moved %.4f\n", n, fails, worstErr, worstHip);
	return fails || !n ? 1 : 0;
}
