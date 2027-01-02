// Offline check of src/PoseFilter.h: a clip that snaps 60 degrees, at several frame rates.
#include "PoseFilter.h"

#include <cstdio>
#include <limits>

using zen::Qs;

static int g_fail = 0;
static void Check(bool a_ok, const char* a_what, float a_fps)
{
	if (!a_ok) {
		++g_fail;
	}
	std::printf("%s  %s (%.0f fps)\n", a_ok ? "ok  " : "FAIL", a_what, a_fps);
}

static Qs Pose(float a_deg, float a_sign = 1.0f)
{
	const float h = a_deg * 0.5f / 57.29578f;
	return Qs{ { a_deg, 0, 0, 0 }, { a_sign * std::sin(h), 0, 0, a_sign * std::cos(h) }, { 1, 1, 1, 0 } };
}

int main()
{
	for (float fps : { 30.0f, 60.0f, 144.0f }) {
		const float     dt = 1.0f / fps;
		const float     half[2]{ 0.07f, 0.0f };
		zen::PoseFilter f;
		zen::Envelope   e;
		Qs              prev = Pose(0);
		float           worst = 0, lagEnd = 0, at = 0;
		bool            through = true, unit = true;
		for (int i = 0; i * dt < 2.0f; ++i) {
			const float t = i * dt;
			if (t >= 0.5f && t - dt < 0.5f) {
				e.Kick(1.0f);
			}
			// starts 60 deg in 0.1 s, the sign flip checks the quaternion's short way round
			const float want = 60.0f * std::clamp((t - 0.5f) / 0.1f, 0.0f, 1.0f);
			Qs          p[2]{ Pose(want, i % 2 ? -1.0f : 1.0f), Pose(want) };
			const Qs    raw = p[1];
			lagEnd = f.Apply(p, half, 2, e.Tick(dt, false), dt);
			through &= zen::AngleDeg(p[1], raw) < 0.05f;
			const float n = p[0].q[0] * p[0].q[0] + p[0].q[3] * p[0].q[3];
			unit &= std::abs(n - 1.0f) < 1e-3f;
			const float step = zen::AngleDeg(p[0], prev) / dt;
			if (step > worst) {
				worst = step;
				at = t;
			}
			prev = p[0];
		}
		std::printf("      fastest turn %.0f deg/s at %.2f s (raw clip 600)\n", worst, at);
		Check(worst < 540.0f, "the snap is softened", fps);
		Check(lagEnd < 0.05f && zen::AngleDeg(prev, Pose(60)) < 0.05f, "ends exactly on the animation", fps);
		Check(through, "untouched bones pass through", fps);
		Check(unit, "rotations stay normalised", fps);

		// an attack begins mid-ease: gone within 0.1 s
		zen::Envelope s;
		s.Kick(1.0f);
		for (int i = 0; i * dt < 0.1f; ++i) {
			s.Tick(dt, false);
		}
		float left = 1.0f;
		for (int i = 0; i * dt < 0.1f; ++i) {
			left = s.Tick(dt, true);
		}
		Check(left == 0.0f, "an attack switches it off within 0.1 s", fps);
		// paused frame, and a bad value from the graph
		Qs bad[2]{ Pose(10), Pose(10) };
		bad[0].q[0] = std::numeric_limits<float>::quiet_NaN();
		f.Apply(bad, half, 2, 1.0f, dt);
		Qs good[2]{ Pose(60), Pose(60) };
		f.Apply(good, half, 2, 1.0f, 0.0f);
		f.Apply(good, half, 2, 1.0f, dt);
		Check(zen::Finite(good[0]), "recovers from a bad value and a pause", fps);
	}
	std::printf("%d failures\n", g_fail);
	return g_fail;
}
