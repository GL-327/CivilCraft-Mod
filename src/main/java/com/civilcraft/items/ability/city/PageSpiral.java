package com.civilcraft.items.ability.city;

/** The way of a loose page: up out of the book, round it in a widening spiral and down at the edge. Nothing here knows the game. */
final class PageSpiral {
	/** How far the pages reach. */
	static final double REACH = 5;
	/** Ticks a page flies. */
	static final int FLIES = 27;
	private static final double TURNS = 1.4;
	private static final double UP = 1.5;

	/** Where a page is, as seen from the book: {@code angle} is the way it looks, in degrees. {@code size} goes to nothing at the end. */
	record Place(double x, double y, double z, double angle, double size) {
	}

	private PageSpiral() {
	}

	/** A page that left in the direction {@code start} so many ticks ago. {@code low} from 0 to 1 says how low it flies. */
	static Place at(double start, double low, int ticks) {
		double k = Math.clamp(ticks / (double) FLIES, 0, 1);
		double r = 0.25 + (REACH - 0.25) * Math.pow(k, 0.85);
		double angle = start + TURNS * 360 * Math.pow(k, 0.8), a = Math.toRadians(angle);
		double y = 0.2 + Math.sin(Math.min(1, k * 1.6) * Math.PI) * UP * (1 - low * 0.5) - k * k * (0.7 + low * 0.8);
		double size = Math.min(1, k * 5) * (k > 0.85 ? Math.max(0, (1 - k) / 0.15) : 1);
		return new Place(Math.cos(a) * r, y, Math.sin(a) * r, angle, size);
	}
}
