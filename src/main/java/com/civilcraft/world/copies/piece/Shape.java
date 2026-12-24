package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.land.Column;

/**
 * One big shape of a set piece: where it stands on the ground and what it is made of. The shape answers where a column falls in
 * it ({@link At}) and its {@link Section} lays the blocks. {@link Ring} is an oval band or a whole oval, {@link Strip} a long band
 * along a line, which a hull, a road, a ramp or a colonnade is, and {@link Rect} a block of ground, which a pyramid, a terrace or a
 * grid of pits is.
 */
public abstract class Shape {
	private Section section = (c, at) -> {
	};
	private int bayCount;
	private double baySize;
	private int low;
	private int high;

	/** What it is made of. */
	public Shape section(Section section) {
		this.section = section;
		return this;
	}

	/** Cut into {@code count} bays of the same length along it, as a ring of 80 arches is. */
	public Shape bays(int count) {
		this.bayCount = count;
		this.baySize = 0;
		return this;
	}

	/** Cut into bays of {@code size} blocks along it, as a colonnade or a row of house fronts is. */
	public Shape bay(double size) {
		this.baySize = size;
		this.bayCount = 0;
		return this;
	}

	/** How far below and above the piece's ground it reaches, for its bounds. */
	public Shape reaches(int below, int above) {
		this.low = -below;
		this.high = above;
		return this;
	}

	int low() {
		return low;
	}

	int high() {
		return high;
	}

	/** The columns it stands on, at most. Heights are left at nought. */
	public abstract Box plan();

	/** Fills in where a column falls in it, or false when the column is not in it. */
	abstract boolean locate(int x, int z, At at);

	/** About how many blocks a column is outside it, measured to its outer edge: nought or less inside. */
	abstract double outside(int x, int z);

	/** Lays a column that is in it. False when it is not. */
	final boolean lay(Column c, At at) {
		if (!locate(c.x, c.z, at)) {
			return false;
		}
		cut(at);
		section.lay(c, at);
		return true;
	}

	/** Where a column falls, for tests and for authors working out a spot. Null when it is not in the shape. */
	public final At where(int x, int z) {
		At at = new At();
		at.x = x;
		at.z = z;
		if (!locate(x, z, at)) {
			return null;
		}
		cut(at);
		return at;
	}

	private void cut(At at) {
		if (bayCount > 0) {
			at.bays(at.length / bayCount, bayCount);
		} else if (baySize > 0) {
			at.bays(baySize, Integer.MAX_VALUE);
		} else {
			at.bays(0, 0);
		}
	}
}
