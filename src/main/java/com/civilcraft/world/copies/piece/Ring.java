package com.civilcraft.world.copies.piece;

/**
 * An oval band between an outer oval and an inner one, or a whole oval when the inner is nought: an arena's tiers, a ring of
 * stones, a round tower, a ditch and bank. {@code u} runs round it from its east end toward the south, measured along the outer
 * oval, so bays come out the same length all the way round. {@code v} is blocks in from the outer edge along a line to the
 * middle, and {@code width} is how far that line runs before it meets the inner oval (or the middle).
 */
public final class Ring extends Shape {
	private static final int SAMPLES = 2048;
	private final double cx;
	private final double cz;
	private final double a;
	private final double b;
	private final double ia;
	private final double ib;
	/** Distance round the outer oval at each step of its angle. */
	private final double[] round = new double[SAMPLES + 1];

	/**
	 * Middle at {@code x, z} (the middle of that block), outer half widths {@code a} along x and {@code b} along z, and inner
	 * half widths {@code ia} and {@code ib}, both nought for a whole oval.
	 */
	public Ring(int x, int z, double a, double b, double ia, double ib) {
		if (a <= 0 || b <= 0 || ia < 0 || ib < 0 || ia >= a || ib >= b || (ia == 0) != (ib == 0)) {
			throw new IllegalArgumentException("a ring needs an outer oval round its inner one");
		}
		this.cx = x + 0.5;
		this.cz = z + 0.5;
		this.a = a;
		this.b = b;
		this.ia = ia;
		this.ib = ib;
		double px = a, pz = 0;
		for (int i = 1; i <= SAMPLES; i++) {
			double t = Math.PI * 2 * i / SAMPLES, nx = a * Math.cos(t), nz = b * Math.sin(t);
			round[i] = round[i - 1] + Math.hypot(nx - px, nz - pz);
			px = nx;
			pz = nz;
		}
	}

	/** A whole oval, for a floor or a tower. */
	public static Ring whole(int x, int z, double a, double b) {
		return new Ring(x, z, a, b, 0, 0);
	}

	/** How far round the outer oval. */
	public double perimeter() {
		return round[SAMPLES];
	}

	@Override
	public Box plan() {
		return new Box((int) Math.floor(cx - a), 0, (int) Math.floor(cz - b), (int) Math.ceil(cx + a), 0, (int) Math.ceil(cz + b));
	}

	@Override
	boolean locate(int x, int z, At at) {
		double dx = x + 0.5 - cx, dz = z + 0.5 - cz, ro = Math.hypot(dx / a, dz / b);
		if (ro > 1) {
			return false;
		}
		double p = Math.hypot(dx, dz), out = ro > 1e-9 ? (1 - ro) * p / ro : Math.min(a, b), in;
		if (ia > 0) {
			double ri = Math.hypot(dx / ia, dz / ib);
			if (ri < 1) {
				return false;
			}
			in = (ri - 1) * p / ri;
		} else {
			in = p;
		}
		double t = Math.atan2(dz / b, dx / a);
		if (t < 0) {
			t += Math.PI * 2;
		}
		double step = t / (Math.PI * 2) * SAMPLES;
		int i = Math.min(SAMPLES - 1, (int) step);
		at.u = round[i] + (round[i + 1] - round[i]) * (step - i);
		at.v = out;
		at.width = out + in;
		at.length = perimeter();
		at.edge = ia > 0 ? Math.min(out, in) : out;
		at.lx = dx;
		at.lz = dz;
		return true;
	}

	@Override
	double outside(int x, int z) {
		double dx = x + 0.5 - cx, dz = z + 0.5 - cz, ro = Math.hypot(dx / a, dz / b), p = Math.hypot(dx, dz);
		return ro > 1e-9 ? (ro - 1) * p / ro : -Math.min(a, b);
	}
}
