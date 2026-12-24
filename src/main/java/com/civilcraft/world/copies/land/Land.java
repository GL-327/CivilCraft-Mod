package com.civilcraft.world.copies.land;

import com.civilcraft.world.copies.Blk;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The ground of one copy. A land is asked for one column at a time and must answer from position and seed alone, so a chunk can
 * be made in any order and a structure can ask how high the ground is before that ground exists.
 */
public abstract class Land {
	protected final long seed;

	protected Land(long seed) {
		this.seed = seed;
	}

	/** The height of the top solid block of open ground. Structures stand on this. */
	public abstract int surface(int x, int z);

	/** How far apart the columns are whose height is cheap to ask for. Whoever only wants to know how the land lies asks for those. */
	public int grain() {
		return 1;
	}

	/** Which of the copy's biomes a spot is in, as an index into its list, or -1 to keep the original world's biome there. */
	public abstract int biome(int x, int z);

	/** Lays the column. For a land of its own it starts empty; for an {@link Echo} it starts as the original world's. */
	public abstract void column(Column c);

	/**
	 * Told once, before any ground is made, which structures stand here. {@link #surface} may not ask them for anything: they ask it where
	 * to stand.
	 */
	public void stands(com.civilcraft.world.copies.CopySites sites) {
	}

	/** Trees, spires and whatever else stands on the ground, once the chunk and its neighbours have ground. */
	public void dress(Dresser d) {
	}

	/** Whether the ground starts as the original world's, with its caves and water, and is changed from there. */
	public boolean echo() {
		return false;
	}

	/** Whether the original's trees, grass and ores are grown on it as well. */
	public boolean original() {
		return echo();
	}

	/**
	 * The set pieces standing on this land, made from the seed with the land. Each is laid over every column it covers after
	 * {@link #column}, and ores, trees and structures keep out of it. A land with a piece answers {@link #surface} through
	 * {@link com.civilcraft.world.copies.piece.SetPiece#surface} so the two agree.
	 */
	public java.util.List<com.civilcraft.world.copies.piece.SetPiece> pieces() {
		return java.util.List.of();
	}

	public int seaLevel() {
		return 63;
	}

	/** How much it minds a structure here that reaches {@code half} blocks to each side. A hundred or more keeps it away, as on a field or in a river. */
	public double minds(int x, int z, int half) {
		return 0;
	}

	protected static BlockState b(String id) {
		return Blk.of(id);
	}
}
