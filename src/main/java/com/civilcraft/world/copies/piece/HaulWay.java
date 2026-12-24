package com.civilcraft.world.copies.piece;

import net.minecraft.world.phys.Vec3;

/**
 * The way a stone goes in F11: up the free lane of a ramp, round the corner, over the edge of the field and along it to the stack it is
 * for. Only sums. Places are counted from the middle of the pyramid and the height of the desert, and how far along it something is, is
 * counted in blocks over the ground.
 */
public final class HaulWay {
	/** Where a stack is seen from the way: how far in from the edge the way runs past the stacks, and how far along a stack a sledge stops. */
	private static final int PAST = 17, STOP = 5;
	/** How much longer a ramp is than what it counts along its side, since it leans in. */
	private static final double LEANS = Math.hypot(1, Pyramid.RUN / (double) Pyramid.RISE / Pyramid.SLOPE);
	private static final double CORNER = Pyramid.WIDE - Pyramid.GOING;

	private final Vec3[] at;
	private final double[] from;
	/** How far along it the level part begins. */
	public final double level;

	public HaulWay(int ramp, int stack) {
		double lane = Pyramid.HALF + CORNER, bend = Pyramid.BEND, edge = Pyramid.FIELD + CORNER, head = Pyramid.TURN + bend - Pyramid.HEAD;
		double[][] p = {{lane, 0, -Pyramid.HALF}, {bend + CORNER, Pyramid.CORNER, Pyramid.TURN - Pyramid.HALF}, {bend + CORNER, Pyramid.CORNER, bend + CORNER}, {bend, Pyramid.CORNER, bend + CORNER}, {head, Pyramid.TOP, edge},
			{head - 3, Pyramid.TOP, edge}, {head - 34, Pyramid.TOP, Pyramid.FIELD - PAST}, {PyramidTop.STACK_FIRST - PyramidTop.STACK_APART * stack + STOP, Pyramid.TOP, Pyramid.FIELD - PAST}};
		at = new Vec3[p.length];
		from = new double[p.length];
		for (int i = 0; i < p.length; i++) {
			double x = p[i][0], z = p[i][2];
			for (int turn = 0; turn < ramp; turn++) {
				double old = x;
				x = -z;
				z = old;
			}
			at[i] = new Vec3(x, p[i][1], z);
			from[i] = i == 0 ? 0 : from[i - 1] + at[i].subtract(at[i - 1]).horizontalDistance();
		}
		level = from[4];
	}

	/** How far along the way a place on the ramp is that is {@code along} blocks along that. */
	public static double begin(double along) {
		return along < Pyramid.TURN ? along * LEANS : Pyramid.TURN * LEANS + 2 * CORNER + Pyramid.BEND + Pyramid.HALF - Pyramid.TURN + (along - Pyramid.TURN) * LEANS;
	}

	public double length() {
		return from[from.length - 1];
	}

	private int leg(double s) {
		int leg = 0;
		while (leg < from.length - 2 && s >= from[leg + 1]) {
			leg++;
		}
		return leg;
	}

	/** The ground at a place along it. */
	public Vec3 at(double s) {
		int leg = leg(s);
		return at[leg].lerp(at[leg + 1], Math.clamp((s - from[leg]) / (from[leg + 1] - from[leg]), 0, 1));
	}

	/** Which way it goes there, 1 long over the ground, and up by as much as it climbs. */
	public Vec3 way(double s) {
		int leg = leg(s);
		return at[leg + 1].subtract(at[leg]).scale(1 / (from[leg + 1] - from[leg]));
	}

	public boolean climbs(double s) {
		return Math.abs(way(s).y) > 0.01;
	}

	/** The place along it that is nearest to somebody, looked for between two others. */
	public double nearest(Vec3 who, double least, double most) {
		double best = least, near = Double.MAX_VALUE;
		for (double s = Math.max(0, least); s <= Math.min(most, length() + 14); s += 0.5) {
			Vec3 here = s > length() ? at(length()).add(way(length()).scale(s - length())) : at(s);
			double far = here.subtract(who).horizontalDistanceSqr();
			if (far < near) {
				near = far;
				best = s;
			}
		}
		return best;
	}
}
