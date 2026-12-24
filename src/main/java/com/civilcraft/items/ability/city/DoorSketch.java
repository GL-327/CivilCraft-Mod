package com.civilcraft.items.ability.city;

import java.util.ArrayList;
import java.util.List;

/**
 * How somebody in a hurry draws a door with chalk: the frame first, then two panels and a gable. Places are blocks to the right of the
 * middle and up from the floor, times are ticks since the chalk touched the wall. Nothing here knows the game.
 */
final class DoorSketch {
	/** The way through. */
	static final double WIDTH = 0.98;
	static final double HEIGHT = 1.98;
	/** How much of a line the chalk draws in a tick. */
	private static final double SPEED = 0.62;

	/** One line. {@code over} marks the ones above the door, which are left out where the wall ends. */
	record Stroke(double x0, double y0, double x1, double y1, double wide, boolean over, int start, int ticks) {
		double length() {
			return Math.hypot(x1 - x0, y1 - y0);
		}

		/** The turn of the line on the wall, in degrees. */
		double angle() {
			return Math.toDegrees(Math.atan2(y1 - y0, x1 - x0));
		}
	}

	private static final double[][] FRAME = {
		{-0.57, 0.02, -0.54, 2.07, 0.62}, {-0.64, 2.04, 0.62, 2.02, 0.66}, {0.55, 2.09, 0.57, 0.02, 0.62}, {0.66, 0.05, -0.65, 0.04, 0.58},
	};
	private static final double[][] INSIDE = {
		{-0.35, 1.13, -0.34, 1.82, 0.4}, {-0.36, 1.8, 0.35, 1.81, 0.4}, {0.34, 1.83, 0.33, 1.14, 0.4}, {0.36, 1.15, -0.37, 1.14, 0.4},
		{-0.34, 0.25, -0.35, 0.86, 0.4}, {-0.36, 0.85, 0.34, 0.84, 0.4}, {0.33, 0.87, 0.35, 0.24, 0.4}, {0.36, 0.27, -0.36, 0.26, 0.4},
	};
	private static final double[][] OVER = {
		{-0.7, 2.18, 0.02, 2.52, 0.56}, {-0.03, 2.53, 0.71, 2.17, 0.56},
	};

	private DoorSketch() {
	}

	/** Every line in the order it is drawn. With {@code over} false the gable is left out. */
	static List<Stroke> strokes(boolean over) {
		List<Stroke> out = new ArrayList<>();
		int at = add(out, FRAME, false, 0);
		if (over) {
			at = add(out, OVER, true, at);
		}
		add(out, INSIDE, false, at);
		return List.copyOf(out);
	}

	/** When the last line is finished. */
	static int ticks(List<Stroke> strokes) {
		return strokes.stream().mapToInt(s -> s.start() + s.ticks()).max().orElse(0);
	}

	private static int add(List<Stroke> out, double[][] lines, boolean over, int from) {
		int at = from;
		for (double[] l : lines) {
			int ticks = Math.max(1, (int) Math.round(Math.hypot(l[2] - l[0], l[3] - l[1]) / SPEED));
			out.add(new Stroke(l[0], l[1], l[2], l[3], l[4], over, at, ticks));
			at += ticks;
		}
		return at;
	}
}
