package com.civilcraft.world.copies.piece;

/**
 * A block of ground lined up with the world: a pyramid, a stack of terraces, a pit, a square. {@code edge} is blocks in from the
 * nearest side, which is all a stepped shape needs. Cut into a grid with {@link #cells}, each column also knows its cell, for
 * pits of figures, halls of pigeonholes or streets of houses repeated across it.
 */
public final class Rect extends Shape {
	private final double cx;
	private final double cz;
	private final double hx;
	private final double hz;
	private double cellX;
	private double cellZ;

	/** Middle at {@code x, z} (the middle of that block), {@code sizeX} by {@code sizeZ} blocks. */
	public Rect(int x, int z, int sizeX, int sizeZ) {
		if (sizeX < 1 || sizeZ < 1) {
			throw new IllegalArgumentException("a rect needs a size");
		}
		this.cx = x + 0.5;
		this.cz = z + 0.5;
		this.hx = sizeX / 2.0;
		this.hz = sizeZ / 2.0;
	}

	/** Cut into cells {@code sizeX} by {@code sizeZ}, counted from the north west corner. */
	public Rect cells(double sizeX, double sizeZ) {
		this.cellX = sizeX;
		this.cellZ = sizeZ;
		return this;
	}

	@Override
	public Box plan() {
		return new Box((int) Math.floor(cx - hx), 0, (int) Math.floor(cz - hz), (int) Math.ceil(cx + hx) - 1, 0, (int) Math.ceil(cz + hz) - 1);
	}

	@Override
	boolean locate(int x, int z, At at) {
		double dx = x + 0.5 - cx, dz = z + 0.5 - cz;
		if (Math.abs(dx) > hx || Math.abs(dz) > hz) {
			return false;
		}
		at.u = dx + hx;
		at.v = dz + hz;
		at.length = hx * 2;
		at.width = hz * 2;
		at.edge = Math.min(hx - Math.abs(dx), hz - Math.abs(dz));
		at.lx = dx;
		at.lz = dz;
		if (cellX > 0 && cellZ > 0) {
			at.cellX = (int) Math.floor(at.u / cellX);
			at.cellZ = (int) Math.floor(at.v / cellZ);
			at.inCellX = at.u - at.cellX * cellX;
			at.inCellZ = at.v - at.cellZ * cellZ;
		}
		return true;
	}

	@Override
	double outside(int x, int z) {
		double ox = Math.abs(x + 0.5 - cx) - hx, oz = Math.abs(z + 0.5 - cz) - hz;
		return ox > 0 && oz > 0 ? Math.hypot(ox, oz) : Math.max(ox, oz);
	}
}
