package com.civilcraft.world.copies;

/**
 * How deep along its line a copy is, and with it how strong everything there is. Every copy of one letter is as strong as the
 * rest of that letter: this table is the only place those numbers are written.
 *
 * <p>{@code depth} drives prices, rarities, boss health and how soon a copy notices you, and runs past 0 and 1 at the ends.
 * {@code reading} is the old depth on the scale of 1 to 124 that the creatures, caches and work orders still count in.
 */
public enum Letter {
	A(-0.15, 5, 0.24, 0.40, 1, 28, 2),
	B(0.06, 12, 0.39, 0.60, 1, 44, 4),
	C(0.50, 32, 1.06, 3, 70, 40),
	D(0.94, 52, 2.88, 4, 96, 112),
	E(1.10, 60, 4.10, 5, 98, 118),
	F(1.22, 66, 5.40, 5, 100, 124),
	/** One level under F, and so far on line 2 only. Every other line still ends at F. */
	G(1.26, 68, 5.90, 5, 100, 124),
	/** Where every line ends, after the last letter. */
	BOTTOM(1.30, 70, 6.50, 5, 100, 124);

	public final double depth;
	public final int mobLevel;
	/** How strong the keeper takes its visitors to be, next to gear of the middle of the game. */
	public final double power;
	/** The same for what is made there. Up on A and B it runs ahead of {@link #power}, or nobody would change out of the iron they came in. */
	public final double made;
	/** The gear tier what is made there asks a skill for. */
	public final int tier;
	/** Warp in percent, the same all through the copy. */
	public final int warp;
	public final int reading;

	Letter(double depth, int mobLevel, double power, int tier, int warp, int reading) {
		this(depth, mobLevel, power, power, tier, warp, reading);
	}

	Letter(double depth, int mobLevel, double power, double made, int tier, int warp, int reading) {
		this.depth = depth;
		this.mobLevel = mobLevel;
		this.power = power;
		this.made = made;
		this.tier = tier;
		this.warp = warp;
		this.reading = reading;
	}

	/** The letter below, or null under the last. */
	public Letter next() {
		return ordinal() + 1 < values().length ? values()[ordinal() + 1] : null;
	}

	/** The letter above, or null over A. */
	public Letter previous() {
		return ordinal() > 0 ? values()[ordinal() - 1] : null;
	}

	/** How it is written: {@code B}, or {@code Bottom}. */
	public String written() {
		return this == BOTTOM ? "Bottom" : name();
	}
}
