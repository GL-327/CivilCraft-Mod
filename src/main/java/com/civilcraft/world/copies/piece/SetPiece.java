package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import org.jspecify.annotations.Nullable;

/**
 * Something far bigger than a structure spec: an arena, a liner, a hall, a rocket. It is worked out one column at a time as the
 * land is made, from shapes with sections, so it costs nothing until somebody comes near and is never pasted whole. A land hands
 * its pieces over in {@link com.civilcraft.world.copies.land.Land#pieces()} and everything else follows: the ground is levelled
 * to {@link #base} under it and blended back over the {@link #apron}, ores, trees and the copy's own structures keep out, and the
 * subject, thin point and post can be named spots in it.
 */
public final class SetPiece {
	public final String name;
	/** Its middle, which the shapes are placed round. */
	public final int x;
	public final int z;
	/** The height of its ground. People stand at {@code base + 1}. */
	public final int base;
	public final int apron;
	private final List<Shape> shapes;
	private final Map<String, BlockPos> zones;
	private final List<Mover> movers;
	private final Box bounds;
	private final Box outer;

	private SetPiece(Builder b) {
		this.name = b.name;
		this.x = b.x;
		this.z = b.z;
		this.base = b.base;
		this.apron = b.apron;
		this.shapes = List.copyOf(b.shapes);
		this.zones = Map.copyOf(b.zones);
		this.movers = List.copyOf(b.movers);
		Box all = null;
		for (Shape shape : shapes) {
			Box plan = shape.plan();
			Box tall = new Box(plan.minX(), base + shape.low(), plan.minZ(), plan.maxX(), base + shape.high(), plan.maxZ());
			all = all == null ? tall : all.union(tall);
		}
		if (all == null) {
			throw new IllegalArgumentException(name + " has no shapes");
		}
		for (BlockPos zone : zones.values()) {
			all = all.union(new Box(zone.getX(), zone.getY(), zone.getZ(), zone.getX(), zone.getY(), zone.getZ()));
		}
		this.bounds = all;
		this.outer = all.grow(apron);
	}

	/** A piece called {@code name} with its middle at {@code x, z} and its ground at {@code base}. */
	public static Builder at(String name, int x, int z, int base) {
		return new Builder(name, x, z, base);
	}

	/**
	 * A spot picked from the seed {@code from} to {@code to} blocks from the middle of the world, for a piece's middle. The
	 * same seed and salt always give the same spot.
	 */
	public static int[] spot(long seed, int salt, int from, int to) {
		double angle = Noise.unit(Noise.hash(seed, 6151, salt)) * Math.PI * 2, far = from + (to - from) * Noise.unit(Noise.hash(seed, 6152, salt));
		return new int[] {(int) Math.round(Math.cos(angle) * far), (int) Math.round(Math.sin(angle) * far)};
	}

	/** Every block it may set, from the deepest to the tallest. */
	public Box bounds() {
		return bounds;
	}

	/** Its bounds with the apron round them: the ground it changes. */
	public Box outer() {
		return outer;
	}

	/** Whether a column is in its ground or its apron. */
	public boolean covers(int x, int z) {
		return outer.covers(x, z);
	}

	/** How far a column is outside every shape, in blocks: nought or less on one. */
	public double outside(int x, int z) {
		double best = Double.MAX_VALUE;
		for (Shape shape : shapes) {
			best = Math.min(best, shape.outside(x, z));
		}
		return best;
	}

	/**
	 * The ground at a column once the piece stands: its own height on and under its shapes, the land's {@code natural} height
	 * away from it and a blend over the apron. A land with a piece answers {@code surface} with this.
	 */
	public int surface(int x, int z, int natural) {
		if (!covers(x, z)) {
			return natural;
		}
		double out = outside(x, z);
		if (out <= 0) {
			return base;
		}
		if (out >= apron) {
			return natural;
		}
		double t = Noise.step(0, apron, out);
		return (int) Math.round(base + (natural - base) * t);
	}

	/** Levels the ground of a column the land has just laid and lays the piece's shapes in it. Does nothing off the piece. */
	public void column(Column c) {
		if (!covers(c.x, c.z)) {
			return;
		}
		int top = c.top(), ground = surface(c.x, c.z, top);
		if (top >= c.minY && ground != top) {
			BlockState skin = c.get(top), under = c.solid(top - 3) ? c.get(top - 3) : skin;
			if (ground < top) {
				c.fill(ground + 1, top, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());
			} else {
				c.fill(top + 1, ground - 1, under);
			}
			c.set(ground, skin);
		}
		for (Shape shape : shapes) {
			At at = new At();
			at.x = c.x;
			at.z = c.z;
			at.base = base;
			shape.lay(c, at);
		}
	}

	/** A named spot in it, such as {@code subject}, {@code thin} or {@code post}, or null. */
	public @Nullable BlockPos zone(String zone) {
		return zones.get(zone);
	}

	public Map<String, BlockPos> zones() {
		return zones;
	}

	public List<Shape> shapes() {
		return shapes;
	}

	public List<Mover> movers() {
		return movers;
	}

	/** Whether any of these pieces covers a column. */
	public static boolean anyCovers(List<SetPiece> pieces, int x, int z) {
		for (SetPiece piece : pieces) {
			if (piece.covers(x, z)) {
				return true;
			}
		}
		return false;
	}

	/** Whether any of these pieces, with its apron and {@code margin} more, meets an area. Structures keep out of what this answers. */
	public static boolean anyMeets(List<SetPiece> pieces, int fromX, int fromZ, int toX, int toZ, int margin) {
		for (SetPiece piece : pieces) {
			if (piece.outer().grow(margin).meets(fromX, fromZ, toX, toZ)) {
				return true;
			}
		}
		return false;
	}

	public static final class Builder {
		private final String name;
		private final int x;
		private final int z;
		private final int base;
		private int apron = 48;
		private final List<Shape> shapes = new ArrayList<>();
		private final Map<String, BlockPos> zones = new LinkedHashMap<>();
		private final List<Mover> movers = new ArrayList<>();

		private Builder(String name, int x, int z, int base) {
			this.name = name;
			this.x = x;
			this.z = z;
			this.base = base;
		}

		/** How many blocks round it the ground is blended back to the land's own. At least one more than a tree can reach. */
		public Builder apron(int blocks) {
			if (blocks <= Dresser.REACH) {
				throw new IllegalArgumentException("an apron under " + (Dresser.REACH + 1) + " lets trees reach in");
			}
			this.apron = blocks;
			return this;
		}

		/** Leaves the land round it as it is, for a piece that ends in walls of its own. Nothing that grows wide may stand beside it. */
		public Builder sheer() {
			this.apron = 0;
			return this;
		}

		/** A shape, laid after the ones before it. */
		public Builder add(Shape shape) {
			shapes.add(shape);
			return this;
		}

		/** A named spot {@code dx, dy, dz} from its middle and ground. {@code subject}, {@code thin} and {@code post} are found by the copy. */
		public Builder zone(String zone, int dx, int dy, int dz) {
			zones.put(zone, new BlockPos(x + dx, base + dy, z + dz));
			return this;
		}

		/** Something that moves, shown near people within {@link Motion}'s budget. */
		public Builder mover(Mover mover) {
			if (mover.elements() < 1 || mover.elements() > Motion.MOST_ELEMENTS) {
				throw new IllegalArgumentException("a mover shows 1 to " + Motion.MOST_ELEMENTS + " elements at a spot");
			}
			movers.add(mover);
			return this;
		}

		public SetPiece build() {
			return new SetPiece(this);
		}
	}
}
