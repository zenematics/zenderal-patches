#pragma once

// The smoothing itself, with no game types, so tools/filter-test.cpp can check it offline.

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <vector>

namespace zen
{
	// hkQsTransform: translation xyzw, rotation quaternion xyzw, scale xyzw
	struct Qs
	{
		float t[4];
		float q[4];
		float s[4];
	};
	static_assert(sizeof(Qs) == 0x30);

	inline bool Finite(const Qs& a_x)
	{
		for (int i = 0; i < 4; ++i) {
			if (!std::isfinite(a_x.t[i]) || !std::isfinite(a_x.q[i])) {
				return false;
			}
		}
		return true;
	}

	// Angle between two unit quaternions, degrees.
	inline float AngleDeg(const Qs& a_a, const Qs& a_b)
	{
		float d = 0.0f;
		for (int i = 0; i < 4; ++i) {
			d += a_a.q[i] * a_b.q[i];
		}
		return 2.0f * std::acos(std::clamp(std::abs(d), 0.0f, 1.0f)) * 57.29578f;
	}

	// How much smoothing is on, 0..1. A start, stop or turn kicks it; it rises fast, holds, then fades to nothing, so
	// steady movement plays the animation exactly. Suppression (attacks, blocks, dodges) brings it to 0 in kOff.
	class Envelope
	{
	public:
		float hold{ 0.08f };
		float fade{ 0.35f };

		void Kick(float a_strength)
		{
			if (a_strength >= target) {
				target = std::min(a_strength, 1.0f);
				held = 0.0f;
			}
		}

		float Tick(float a_dt, bool a_suppress)
		{
			if (a_suppress) {
				target = 0.0f;
				value = std::max(0.0f, value - a_dt / kOff);
				return value;
			}
			held += a_dt;
			if (held > hold) {
				target = std::max(0.0f, target - a_dt / std::max(fade, 0.01f));
			}
			value = value < target ? std::min(target, value + a_dt / kOn) : target;
			return value;
		}

		void  Reset() { value = target = held = 0.0f; }
		float Value() const { return value; }

	private:
		static constexpr float kOn = 0.05f;
		static constexpr float kOff = 0.06f;
		float                  value{ 0.0f };
		float                  target{ 0.0f };
		float                  held{ 0.0f };
	};

	class PoseFilter
	{
	public:
		void Reset() { state.clear(); }

		// Eases a_pose toward its own target in place. a_halfLife: seconds per bone at full strength, 0 = leave alone.
		// Returns the largest angle (degrees) a bone is held back by.
		float Apply(Qs* a_pose, const float* a_halfLife, std::size_t a_count, float a_strength, float a_dt)
		{
			if (state.size() != a_count) {
				state.assign(a_pose, a_pose + a_count);
				return 0.0f;
			}
			float lag = 0.0f;
			for (std::size_t i = 0; i < a_count; ++i) {
				Qs&         out = a_pose[i];
				Qs&         st = state[i];
				const float h = a_halfLife[i] * a_strength;
				if (h < 1e-4f || !Finite(out) || !Finite(st)) {
					st = out;
					continue;
				}
				const float a = a_dt > 0.0f ? 1.0f - std::exp2(-a_dt / h) : 0.0f;
				float       dot = 0.0f;
				for (int k = 0; k < 4; ++k) {
					dot += st.q[k] * out.q[k];
				}
				const float sign = dot < 0.0f ? -1.0f : 1.0f;
				Qs          r = out;
				float       len = 0.0f;
				for (int k = 0; k < 4; ++k) {
					r.q[k] = st.q[k] + (sign * out.q[k] - st.q[k]) * a;
					len += r.q[k] * r.q[k];
				}
				len = std::sqrt(len);
				if (len < 1e-3f) {
					st = out;
					continue;
				}
				for (int k = 0; k < 4; ++k) {
					r.q[k] /= len;
				}
				for (int k = 0; k < 3; ++k) {
					r.t[k] = st.t[k] + (out.t[k] - st.t[k]) * a;
				}
				lag = std::max(lag, AngleDeg(r, out));
				st = r;
				out = r;
			}
			return lag;
		}

		const std::vector<Qs>& State() const { return state; }

	private:
		std::vector<Qs> state;
	};
}
