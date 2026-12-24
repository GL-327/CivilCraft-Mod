package com.civilcraft.world.copies.piece;

/**
 * Where one column falls in a shape, in the shape's own terms. A {@link Section} reads this and lays the column. Heights are
 * written from {@link #base}, the piece's ground: {@code base} is the top of the ground and people stand at {@code base + 1}.
 */
public final class At {
	/** The column in the world. */
	public int x;
	public int z;
	/** The piece's ground height. */
	public int base;
	/** Blocks along the shape: round a ring from its east end, or from the start of a strip, or west to east across a rect. */
	public double u;
	/** Blocks across the shape: in from a ring's outer edge, from a strip's left edge, or north to south across a rect. */
	public double v;
	/** Blocks from the shape's middle along the world's x and z, or from a strip's start along it and across it. */
	public double lx;
	public double lz;
	/** The shape's length along {@link #u}: a ring's whole way round, a strip's length. */
	public double length;
	/** The shape's width across {@link #v} at this column. */
	public double width;
	/** Blocks in from the nearest edge of the shape. */
	public double edge;
	/** Which bay along {@link #u}, from 0, when the shape is cut into bays. */
	public int bay;
	/** Blocks into that bay, from 0 to {@link #bayLength}. */
	public double inBay;
	public double bayLength;
	/** Which cell of a rect cut into a grid, and blocks into it. Zero when it has no grid. */
	public int cellX;
	public int cellZ;
	public double inCellX;
	public double inCellZ;

	/** How far from the middle of its bay, in blocks, either way. */
	public double fromBayMiddle() {
		return Math.abs(inBay - bayLength / 2);
	}

	/** How far from the nearest end of its bay, in blocks. */
	public double fromBayEnd() {
		return Math.min(inBay, bayLength - inBay);
	}

	void bays(double size, int count) {
		if (count <= 0 || size <= 0) {
			bay = 0;
			inBay = u;
			bayLength = length;
			return;
		}
		bayLength = size;
		bay = (int) Math.floor(u / size);
		inBay = u - bay * size;
		bay = Math.floorMod(bay, count);
	}
}
