package com.civilcraft.world.copies.piece;

/** A box of blocks, both ends included. */
public record Box(int minX, int minY, int minZ, int maxX, int maxY, int maxZ) {
	/** Whether a column passes through it. */
	public boolean covers(int x, int z) {
		return x >= minX && x <= maxX && z >= minZ && z <= maxZ;
	}

	/** Whether any column of an area from one corner to the other passes through it. */
	public boolean meets(int fromX, int fromZ, int toX, int toZ) {
		return fromX <= maxX && toX >= minX && fromZ <= maxZ && toZ >= minZ;
	}

	/** Wider on every side by {@code by}, the height kept. */
	public Box grow(int by) {
		return new Box(minX - by, minY, minZ - by, maxX + by, maxY, maxZ + by);
	}

	public Box union(Box other) {
		return new Box(Math.min(minX, other.minX), Math.min(minY, other.minY), Math.min(minZ, other.minZ), Math.max(maxX, other.maxX),
			Math.max(maxY, other.maxY), Math.max(maxZ, other.maxZ));
	}

	public int sizeX() {
		return maxX - minX + 1;
	}

	public int sizeZ() {
		return maxZ - minZ + 1;
	}
}
