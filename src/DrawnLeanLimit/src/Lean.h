#pragma once

// The lean limit itself, with no game types, so tools/lean-test.cpp can check it offline.

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>

namespace zen
{
	struct Vec { float x, y, z; };
	struct Quat { float x, y, z, w; };

	// hkQsTransform: translation xyzw, rotation quaternion xyzw, scale xyzw
	struct Qs
	{
		float t[4];
		float q[4];
		float s[4];
	};
	static_assert(sizeof(Qs) == 0x30);

	inline Vec   Cross(Vec a, Vec b) { return { a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x }; }
	inline float Length(Vec a) { return std::sqrt(a.x * a.x + a.y * a.y + a.z * a.z); }
	inline Quat  Conj(Quat q) { return { -q.x, -q.y, -q.z, q.w }; }
	inline Quat  Mul(Quat a, Quat b)
	{
		return { a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x,
			a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z };
	}
	inline Vec Rotate(Quat q, Vec v)
	{
		const Vec u{ q.x, q.y, q.z };
		const Vec t = Cross(u, v);
		const Vec t2{ 2 * t.x, 2 * t.y, 2 * t.z };
		const Vec c = Cross(u, t2);
		return { v.x + q.w * t2.x + c.x, v.y + q.w * t2.y + c.y, v.z + q.w * t2.z + c.z };
	}
	inline Quat AxisAngle(Vec a, float r)
	{
		const float s = std::sin(r * 0.5f);
		return { a.x * s, a.y * s, a.z * s, std::cos(r * 0.5f) };
	}

	// Degrees in, degrees out: untouched up to a_start, then eases toward a_max and never passes it.
	inline float SoftCap(float a_lean, float a_start, float a_max)
	{
		const float room = std::max(a_max - a_start, 0.1f);
		return a_lean <= a_start ? a_lean : a_start + room * (1.0f - std::exp(-(a_lean - a_start) / room));
	}

	// Bones of one skeleton, found by name once.
	struct Spine
	{
		static constexpr int kMaxChain = 32;
		int                  chain[kMaxChain]{};  // root .. neck
		int                  count{ 0 };
		int                  base{ -1 };      // index into chain: where the trunk starts (COM)
		int                  bend[3]{ -1, -1, -1 };  // indices into chain: Spn0, Spn1, Spn2

		bool Valid() const { return count > 1 && base >= 0 && bend[0] > base && bend[1] > bend[0] && bend[2] > bend[1] && bend[2] < count - 1; }
	};

	struct Walk
	{
		Quat rot[Spine::kMaxChain];
		Vec  pos[Spine::kMaxChain];
	};

	inline void Forward(const Qs* a_pose, const Spine& a_sp, Walk& a_out)
	{
		Quat r{ 0, 0, 0, 1 };
		Vec  p{ 0, 0, 0 };
		for (int i = 0; i < a_sp.count; ++i) {
			const Qs& b = a_pose[a_sp.chain[i]];
			const Vec o = Rotate(r, { b.t[0], b.t[1], b.t[2] });
			p = { p.x + o.x, p.y + o.y, p.z + o.z };
			r = Mul(r, { b.q[0], b.q[1], b.q[2], b.q[3] });
			a_out.rot[i] = r;
			a_out.pos[i] = p;
		}
	}

	inline Vec Trunk(const Walk& a_w, const Spine& a_sp)
	{
		const Vec a = a_w.pos[a_sp.base], b = a_w.pos[a_sp.count - 1];
		return { b.x - a.x, b.y - a.y, b.z - a.z };
	}
	inline float LeanDeg(Vec v) { return std::atan2(std::hypot(v.x, v.y), v.z) * 57.29578f; }

	struct Result { float before{ 0 }; float after{ 0 }; };

	// Straightens the three spine bones, a third each, until the hip-to-neck line is at the capped angle. Hips and legs stay.
	inline Result Limit(Qs* a_pose, const Spine& a_sp, float a_start, float a_max, float a_weight)
	{
		Walk w;
		Forward(a_pose, a_sp, w);
		const Vec v = Trunk(w, a_sp);
		Result    res;
		res.before = res.after = LeanDeg(v);
		if (!std::isfinite(res.before) || Length(v) < 1.0f) {
			return {};
		}
		const float target = res.before + (SoftCap(res.before, a_start, a_max) - res.before) * std::clamp(a_weight, 0.0f, 1.0f);
		if (res.before - target < 0.05f) {
			return res;
		}
		Vec         axis{ v.y, -v.x, 0.0f };  // v x up: a positive turn brings the trunk upright
		const float len = Length(axis);
		axis = { axis.x / len, axis.y / len, 0.0f };

		Qs keep[3];
		for (int k = 0; k < 3; ++k) {
			keep[k] = a_pose[a_sp.chain[a_sp.bend[k]]];
		}
		float total = res.before - target;  // degrees over the three bones; the neck moves less than that, so correct twice more
		for (int pass = 0; pass < 4; ++pass) {
			const Quat step = AxisAngle(axis, total / 3.0f / 57.29578f);
			Quat       turned{ 0, 0, 0, 1 };
			for (int k = 0; k < 3; ++k) {
				// Model-space turn about one fixed axis. The bones above have already turned by `turned`, which shares the axis.
				Qs&        b = a_pose[a_sp.chain[a_sp.bend[k]]];
				const Quat parent = Mul(turned, w.rot[a_sp.bend[k] - 1]);
				const Quat local{ keep[k].q[0], keep[k].q[1], keep[k].q[2], keep[k].q[3] };
				Quat       q = Mul(Mul(Conj(parent), Mul(step, parent)), local);
				const float n = std::sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w);
				b.q[0] = q.x / n, b.q[1] = q.y / n, b.q[2] = q.z / n, b.q[3] = q.w / n;
				turned = Mul(step, turned);
			}
			Walk now;
			Forward(a_pose, a_sp, now);
			res.after = LeanDeg(Trunk(now, a_sp));
			if (std::abs(res.after - target) < 0.1f) {
				break;
			}
			total = std::clamp(total + (res.after - target), 0.0f, 90.0f);
		}
		return res;
	}
}
