package com.civilcraft.world.copies.piece;

import java.util.function.DoubleUnaryOperator;

/**
 * A long band along a straight line, at any angle: a hull, a road, a ramp, a colonnade, a rail or a hall. {@code u} runs from
 * the start to the end and {@code v} across it from the left edge, looking along it. The band may be wider in some places than
 * others: a hull narrows to its bow and its stern.
 */
public final class Strip extends Shape {
	private final double x1;
	private final double z1;
	private final double dirX;
	private final double dirZ;
	private final double length;
	private final double widest;
	private final DoubleUnaryOperator half;

	/** From one block to another, {@code width} wide all the way. */
	public Strip(int fromX, int fromZ, int toX, int toZ, double width) {
		this(fromX, fromZ, toX, toZ, width / 2, u -> width / 2);
	}

	/** From one block to another, with {@code half} giving its half width at each distance along it, never more than {@code widest}. */
	public Strip(int fromX, int fromZ, int toX, int toZ, double widest, DoubleUnaryOperator half) {
		this.x1 = fromX + 0.5;
		this.z1 = fromZ + 0.5;
		this.length = Math.hypot(toX - fromX, toZ - fromZ);
		if (length < 1) {
			throw new IllegalArgumentException("a strip needs a length");
		}
		this.dirX = (toX - fromX) / length;
		this.dirZ = (toZ - fromZ) / length;
		this.widest = widest;
		this.half = half;
	}

	/**
	 * A hull {@code beam} wide, its sides running straight for most of its length, narrowing to a point over the last {@code bow}
	 * blocks and rounding off over the first {@code stern} blocks.
	 */
	public static Strip hull(int sternX, int sternZ, int bowX, int bowZ, double beam, double bow, double stern) {
		double length = Math.hypot(bowX - sternX, bowZ - sternZ);
		return new Strip(sternX, sternZ, bowX, bowZ, beam / 2, u -> {
			double h = beam / 2;
			if (u > length - bow) {
				double t = (length - u) / bow;
				h *= Math.sqrt(Math.max(0, t * (2 - t)));
			} else if (u < stern) {
				double t = u / stern;
				h *= Math.sqrt(Math.max(0, 1 - (1 - t) * (1 - t))) * 0.35 + 0.65;
			}
			return h;
		});
	}

	public double length() {
		return length;
	}

	@Override
	public Box plan() {
		double x2 = x1 + dirX * length, z2 = z1 + dirZ * length;
		return new Box((int) Math.floor(Math.min(x1, x2) - widest), 0, (int) Math.floor(Math.min(z1, z2) - widest), (int) Math.ceil(Math.max(x1, x2) + widest), 0,
			(int) Math.ceil(Math.max(z1, z2) + widest));
	}

	@Override
	boolean locate(int x, int z, At at) {
		double px = x + 0.5 - x1, pz = z + 0.5 - z1, u = px * dirX + pz * dirZ, across = px * -dirZ + pz * dirX;
		if (u < 0 || u > length) {
			return false;
		}
		double h = half.applyAsDouble(u);
		if (Math.abs(across) > h) {
			return false;
		}
		at.u = u;
		at.v = across + h;
		at.width = h * 2;
		at.length = length;
		at.edge = Math.min(h - Math.abs(across), Math.min(u, length - u));
		at.lx = u;
		at.lz = across;
		return true;
	}

	@Override
	double outside(int x, int z) {
		double px = x + 0.5 - x1, pz = z + 0.5 - z1, u = px * dirX + pz * dirZ, across = px * -dirZ + pz * dirX;
		double h = half.applyAsDouble(Math.clamp(u, 0, length));
		double along = Math.max(-u, u - length), side = Math.abs(across) - h;
		return along > 0 && side > 0 ? Math.hypot(along, side) : Math.max(along, side);
	}
}
