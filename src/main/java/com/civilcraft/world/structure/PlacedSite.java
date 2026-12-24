package com.civilcraft.world.structure;

import java.util.ArrayList;
import java.util.List;

/**
 * One structure standing in the world, as it is kept in {@code structure_sites.json}. {@code x} and {@code z} are the
 * lowest corner of the footprint and {@code y} is the ground course. Everything in the saved volume before the
 * structure went up is in {@code palette} and {@code saved} (palette indexes layer by layer, row by row, see {@link Packed}),
 * so the site can be put back exactly.
 */
public final class PlacedSite {
	public String id = "";
	public String spec = "";
	public String dimension = "";
	public int x;
	public int y;
	public int z;
	public int rotation;
	public int width;
	public int depth;
	public int minY;
	public int maxY;
	/** Game time of the level when it was placed. */
	public long placedTick;
	/** Set when someone first opens one of its containers. */
	public boolean opened;
	/** Set once its guards have been made, the first time a player came near. See {@code Guards}. */
	public boolean guarded;
	/**
	 * Which drawings it was built from, {@code Structures.EDITION} today. Nought went up before the places were drawn again. One is such a
	 * site that is left as it is, because somebody lives there.
	 */
	public int edition;
	public List<String> palette = new ArrayList<>();
	public String saved = "";
	/** What {@code saved} says in a record from before it was packed: pairs of palette index and run length. */
	public List<Integer> runs = new ArrayList<>();
	/** The box round the site in which land was raised or cut to meet its edge. {@code bank} says what stood there, -1 for what was left alone. */
	public int bankX;
	public int bankY;
	public int bankZ;
	public int bankWidth;
	public int bankHeight;
	public int bankDepth;
	public String bank = "";
	/** Packed block positions of the chests and barrels it made. */
	public List<Long> containers = new ArrayList<>();
	/** Ids of the armour stands it made. */
	public List<String> stands = new ArrayList<>();

	public double centreX() {
		return x + width / 2.0;
	}

	public double centreZ() {
		return z + depth / 2.0;
	}
}
