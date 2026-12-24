package com.civilcraft.bedrock;

/** The maths of aim help: how far apart two directions are and how far to turn one toward the other. */
final class Cone {
	private Cone() {
	}

	/** Degrees between two directions, 0 to 180. A direction with no length is 180 from everything. */
	static double angle(double ax, double ay, double az, double bx, double by, double bz) {
		double lengths = Math.sqrt((ax * ax + ay * ay + az * az) * (bx * bx + by * by + bz * bz));
		if (lengths < 1.0E-9) {
			return 180;
		}
		double cos = (ax * bx + ay * by + az * bz) / lengths;
		return Math.toDegrees(Math.acos(Math.clamp(cos, -1.0, 1.0)));
	}

	static boolean inside(double ax, double ay, double az, double bx, double by, double bz, double halfAngle) {
		return angle(ax, ay, az, bx, by, bz) <= halfAngle;
	}

	/** The half angle of a cone against a mob, or against another player where it is narrower by {@code share}. */
	static double half(double degrees, boolean player, double share) {
		return player ? degrees * share : degrees;
	}

	/**
	 * The velocity turned toward a target by at most {@code maxDegrees}, at the same speed. A target already inside that turn
	 * is pointed at exactly. A velocity or a target with no length is returned as it was.
	 */
	static double[] bend(double vx, double vy, double vz, double tx, double ty, double tz, double maxDegrees) {
		double speed = Math.sqrt(vx * vx + vy * vy + vz * vz);
		double reach = Math.sqrt(tx * tx + ty * ty + tz * tz);
		if (speed < 1.0E-9 || reach < 1.0E-9 || maxDegrees <= 0) {
			return new double[] {vx, vy, vz};
		}
		double[] from = {vx / speed, vy / speed, vz / speed};
		double[] to = {tx / reach, ty / reach, tz / reach};
		double theta = Math.acos(Math.clamp(from[0] * to[0] + from[1] * to[1] + from[2] * to[2], -1.0, 1.0));
		double limit = Math.toRadians(maxDegrees);
		if (theta < 1.0E-6) {
			return new double[] {vx, vy, vz};
		}
		if (theta <= limit) {
			return new double[] {to[0] * speed, to[1] * speed, to[2] * speed};
		}
		if (Math.PI - theta < 1.0E-6) {
			// Straight away from the target: there is no one way round, so the velocity is left alone.
			return new double[] {vx, vy, vz};
		}
		double a = Math.sin(theta - limit) / Math.sin(theta);
		double b = Math.sin(limit) / Math.sin(theta);
		return new double[] {(from[0] * a + to[0] * b) * speed, (from[1] * a + to[1] * b) * speed, (from[2] * a + to[2] * b) * speed};
	}
}
