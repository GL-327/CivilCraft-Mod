package com.civilcraft.items.ability.city;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * Tells who walks through a free standing doorway, from either side. Whoever stands in it when it opens and whoever was turned away has to step
 * out first. Nothing here knows the game.
 */
final class Threshold {
	/** This close to the light, in blocks, somebody is in it. */
	static final double DEEP = 0.3;
	private static final double BELOW = 0.7;

	private final double half;
	private final double high;
	private final Map<UUID, Double> last = new HashMap<>();
	private final Set<UUID> here = new HashSet<>();

	/** Half as wide as the opening is and as high as it is. */
	Threshold(double half, double high) {
		this.half = half;
		this.high = high;
	}

	/** How big the doorway is under a ceiling so many blocks up. It is a little over two of its own size high. */
	static float size(double free) {
		return (float) Math.clamp(free / 2.2, 1.3, 2);
	}

	/** Where somebody is now: before the light or, below 0, behind it, to the side of its middle and over its floor. True when they went in. */
	boolean enters(UUID who, double before, double side, double up) {
		Double was = last.put(who, before);
		here.add(who);
		if (was == null || Math.abs(side) > half || up < -BELOW || up > high) {
			return false;
		}
		return was * before < 0 || Math.abs(was) > DEEP && Math.abs(before) <= DEEP;
	}

	/** After everybody nearby was asked about: whoever was not there is forgotten. */
	void next() {
		last.keySet().retainAll(here);
		here.clear();
	}
}
