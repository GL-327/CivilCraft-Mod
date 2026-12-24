package com.civilcraft.vfx;

/** Easing curves and the small interpolations effects share: scale, colour and flipbook frames. No world access. */
public enum Ease {
	LINEAR {
		@Override
		double shape(double t) {
			return t;
		}
	},
	IN_QUAD {
		@Override
		double shape(double t) {
			return t * t;
		}
	},
	OUT_QUAD {
		@Override
		double shape(double t) {
			return 1 - (1 - t) * (1 - t);
		}
	},
	IN_CUBIC {
		@Override
		double shape(double t) {
			return t * t * t;
		}
	},
	OUT_CUBIC {
		@Override
		double shape(double t) {
			double u = 1 - t;
			return 1 - u * u * u;
		}
	},
	IN_OUT_SINE {
		@Override
		double shape(double t) {
			return 0.5 - 0.5 * Math.cos(Math.PI * t);
		}
	},
	/** Overshoots a little past 1 and settles back. */
	OUT_BACK {
		@Override
		double shape(double t) {
			double u = t - 1;
			return 1 + 2.70158 * u * u * u + 1.70158 * u * u;
		}
	},
	/** Nearly all the travel in the first moments. */
	OUT_EXPO {
		@Override
		double shape(double t) {
			return t >= 1 ? 1 : 1 - Math.pow(2, -10 * t);
		}
	};

	abstract double shape(double t);

	/** 0 at 0 and 1 at 1; input outside 0..1 is clamped. */
	public double at(double t) {
		return shape(Math.max(0, Math.min(1, t)));
	}

	/** {@code a} to {@code b} along this curve. */
	public double between(double a, double b, double t) {
		return lerp(a, b, at(t));
	}

	public static double lerp(double a, double b, double t) {
		return a + (b - a) * t;
	}

	/** Channel by channel blend of two 0xRRGGBB colours; {@code t} is clamped to 0..1. */
	public static int color(int a, int b, double t) {
		double k = Math.max(0, Math.min(1, t));
		int r = (int) Math.round(lerp((a >> 16) & 255, (b >> 16) & 255, k));
		int g = (int) Math.round(lerp((a >> 8) & 255, (b >> 8) & 255, k));
		int bl = (int) Math.round(lerp(a & 255, b & 255, k));
		return (r << 16) | (g << 8) | bl;
	}

	/** How far through {@code duration} ticks starting at {@code start} the effect is, 0 to 1. */
	public static double progress(int age, int start, int duration) {
		return Math.max(0, Math.min(1, (age - start) / (double) Math.max(1, duration)));
	}

	/** The frame of a flipbook shown {@code t} of the way (0 to 1) through its run: the first at 0, the last from 1. */
	public static int frame(double t, int frames) {
		int n = Math.max(1, frames);
		return Math.max(0, Math.min(n - 1, (int) Math.floor(Math.max(0, Math.min(1, t)) * n)));
	}
}
