package com.civilcraft.vfx;

import java.util.ArrayList;
import java.util.List;

/** The timing and shape maths of the slash, telegraph, shockwave and meteor, apart from the world so it can be tested. */
final class Timing {
	/** Frames of the {@code swing} flipbook: 0 to 4 grow the crescent back from its head, 5 to 7 thin it to an after-line. */
	static final int SWING_GROW = 5;
	static final int SWING_FRAMES = 8;
	/** Where the head sits in the sprite, in degrees from the top, and how far the tail can trail, so the head tracks the blade. */
	static final float SWING_HEAD = 62;
	/** Radius of the arc in the sprite, in pixels of 32. */
	static final float SWING_ARC_PIXELS = 13.5f;

	private Timing() {
	}

	/** The swing frame to show {@code tick} ticks after the blade starts, for a blade that crosses in {@code steps} ticks. */
	static int swingFrame(int tick, int steps) {
		int n = Math.max(1, steps);
		if (tick <= n) {
			return Math.max(0, Math.min(SWING_GROW - 1, (int) Math.floor((double) Math.max(0, tick) * SWING_GROW / (n + 1))));
		}
		return Math.min(SWING_FRAMES - 1, SWING_GROW + (tick - n - 1));
	}

	/** Sprite size in blocks that puts the arc at {@code radius} blocks from the pivot. */
	static float swingSize(double radius) {
		return (float) (radius * 32 / SWING_ARC_PIXELS);
	}

	/**
	 * Tick at which a front that expands along an ease out curve (fast, then slow) reaches {@code share} of its radius, over
	 * {@code total} ticks. The inverse of the curve, so rings placed evenly in space arrive further apart in time.
	 */
	static int frontDelay(double share, int total) {
		double x = Math.max(0, Math.min(1, share));
		return (int) Math.round(total * (1 - Math.cbrt(1 - x)));
	}

	/** How far a front has got, 0 to 1 of its radius, {@code t} of the way through its run. */
	static double frontRadius(double t) {
		return Ease.OUT_CUBIC.at(t);
	}

	/**
	 * The tick a telegraph's fill reaches a strip that is {@code share} (0 near the middle, 1 at the rim) of the way out. The fill
	 * touches the rim on the last tick before the hit, and a short warning shows no fill at all.
	 */
	static int telegraphReveal(double share, int ticks) {
		if (ticks < 8) {
			return 1;
		}
		double k = Math.max(0, Math.min(1, share));
		return (int) Math.round(2 + Ease.IN_OUT_SINE.at(k) * (ticks - 6));
	}

	/** Brightness stage of a telegraph rim: 0 calm, 1 warning in the last third, 2 about to land in the last four ticks. */
	static int rimStage(int age, int ticks) {
		int left = ticks - age;
		if (left <= 4) {
			return 2;
		}
		return left * 3 <= ticks ? 1 : 0;
	}

	/** About how long one piece of a telegraph's rim is, in blocks. */
	private static final double PIECE = 1.6;

	/** Pieces of rim round a perimeter {@code length} blocks long, so each is about {@code 1.6} blocks and no more than 28. */
	static int rimSegments(double length) {
		return (int) Math.max(8, Math.min(28, Math.round(length / PIECE)));
	}

	/** Share of the fall already done {@code t} of the way through it: it speeds up like something dropped. */
	static double fall(double t) {
		return Ease.IN_QUAD.at(t);
	}

	/** Tint steps for something cooling: 0 is fresh, 1 is cold. */
	static int cooled(double t, int hot, int cold) {
		return Ease.color(hot, cold, Ease.OUT_QUAD.at(t));
	}

	/**
	 * The outline of a telegraph shape as short straight pieces {x0, z0, x1, z1}, each about {@code length / max} long and joined end to
	 * end. A circle or ring is a polygon with a piece every {@code 1.6} blocks or so; a cone is its two edges and its arc.
	 */
	static List<double[]> rim(Shape shape, int max) {
		List<double[][]> loops = new ArrayList<>(2);
		switch (shape) {
			case Shape.Circle c -> loops.add(circle(c.x(), c.z(), c.radius(), 0, Math.PI * 2, true, max));
			case Shape.Ring r -> {
				// Both edges share the pieces by how long they are.
				double outer = r.inner() > 0.05 ? r.outer() / (r.outer() + r.inner()) : 1;
				loops.add(circle(r.x(), r.z(), r.outer(), 0, Math.PI * 2, true, (int) (max * outer)));
				if (r.inner() > 0.05) {
					loops.add(circle(r.x(), r.z(), r.inner(), 0, Math.PI * 2, true, (int) (max * (1 - outer))));
				}
			}
			case Shape.Line l -> {
				double len = Math.max(1e-6, l.length());
				double ax = (l.toX() - l.fromX()) / len, az = (l.toZ() - l.fromZ()) / len;
				double nx = -az * l.width() / 2, nz = ax * l.width() / 2;
				loops.add(new double[][] {
					{l.fromX() + nx, l.fromZ() + nz}, {l.toX() + nx, l.toZ() + nz}, {l.toX() - nx, l.toZ() - nz}, {l.fromX() - nx, l.fromZ() - nz}});
			}
			case Shape.Cone c -> {
				double base = Math.atan2(c.dirZ(), c.dirX());
				double[][] arc = circle(c.x(), c.z(), c.length(), base - c.halfAngle(), base + c.halfAngle(), false, max);
				double[][] pts = new double[arc.length + 1][];
				pts[0] = new double[] {c.x(), c.z()};
				System.arraycopy(arc, 0, pts, 1, arc.length);
				loops.add(pts);
			}
		}
		double total = 0;
		for (double[][] loop : loops) {
			for (int i = 0; i < loop.length; i++) {
				double[] a = loop[i], b = loop[(i + 1) % loop.length];
				total += Math.hypot(b[0] - a[0], b[1] - a[1]);
			}
		}
		// An arc is cut into pieces already, so only straight edges longer than one piece are cut here.
		double step = Math.max(PIECE * 1.1, total / Math.max(1, max));
		List<double[]> out = new ArrayList<>();
		for (double[][] loop : loops) {
			for (int i = 0; i < loop.length; i++) {
				double[] a = loop[i], b = loop[(i + 1) % loop.length];
				int pieces = Math.max(1, (int) Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / step));
				for (int p = 0; p < pieces; p++) {
					double t0 = (double) p / pieces, t1 = (double) (p + 1) / pieces;
					out.add(new double[] {a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1});
				}
			}
		}
		return out;
	}

	/** Points on an arc, a full turn (closed, no repeated end) or a sweep from {@code a0} to {@code a1}. */
	private static double[][] circle(double x, double z, double r, double a0, double a1, boolean closed, int max) {
		int n = Math.max(8, Math.min(max, rimSegments(r * (a1 - a0))));
		int count = closed ? n : n + 1;
		double[][] pts = new double[count][];
		for (int i = 0; i < count; i++) {
			double a = a0 + (a1 - a0) * i / n;
			pts[i] = new double[] {x + Math.cos(a) * r, z + Math.sin(a) * r};
		}
		return pts;
	}
}
