package com.civilcraft.fishing;

import com.civilcraft.fishing.Water.Habitat;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import com.civilcraft.fishing.Water.Spot;
import com.civilcraft.items.Rarity;
import com.civilcraft.world.tunnel.Depth;
import java.util.EnumSet;
import java.util.Set;
import org.jspecify.annotations.Nullable;

/** One kind of catch: where it lives, when it bites, how big it grows and what it is worth. */
public final class Fish {
	/** What a bait calls: each bait pulls one or two of these. */
	public enum Group {
		SHOAL("Shoal"), BOTTOM("Bottom"), HUNTER("Hunter"), SHELL("Shell"), GLOW("Glow"), ODD("Odd");

		public final String label;

		Group(String label) {
			this.label = label;
		}
	}

	public final String id;
	public final String name;
	public final Group group;
	public final Rarity rarity;
	public final int weight;
	public final int minCm;
	public final int maxCm;
	public final double minKg;
	public final double maxKg;
	public final int value;
	/** The vanilla item id for the four fish that were always here, or null for the species that have an item of their own. */
	public final @Nullable String vanilla;
	public final String lore;
	final Set<Habitat> habitats = EnumSet.noneOf(Habitat.class);
	final Set<Hour> hours = EnumSet.noneOf(Hour.class);
	int minDepth = 1;
	int maxDepth = 99;
	@Nullable Sky needs;
	@Nullable Sky likes;
	int minWarp;
	int maxWarp = 100;
	int minCopy;
	int exactCopy = -1;
	int minLevel;

	Fish(String id, String name, Group group, Rarity rarity, int weight, int minCm, int maxCm, double minKg, double maxKg, int value, @Nullable String vanilla, String lore) {
		this.id = id;
		this.name = name;
		this.group = group;
		this.rarity = rarity;
		this.weight = weight;
		this.minCm = minCm;
		this.maxCm = maxCm;
		this.minKg = minKg;
		this.maxKg = maxKg;
		this.value = value;
		this.vanilla = vanilla;
		this.lore = lore;
	}

	Fish in(Habitat... where) {
		habitats.addAll(Set.of(where));
		return this;
	}

	Fish depth(int min, int max) {
		minDepth = min;
		maxDepth = max;
		return this;
	}

	Fish at(Hour... when) {
		hours.addAll(Set.of(when));
		return this;
	}

	/** Bites only in this weather or a wetter one. */
	Fish needs(Sky sky) {
		needs = sky;
		return this;
	}

	/** Bites three times as often in this weather. */
	Fish likes(Sky sky) {
		likes = sky;
		return this;
	}

	Fish warp(int min, int max) {
		minWarp = min;
		maxWarp = max;
		return this;
	}

	/** Only in copy {@code min} and the ones below it. */
	Fish copies(int min) {
		minCopy = min;
		return this;
	}

	/** Only in that one copy: the half copy nobody counted has a number of its own. */
	Fish only(int copy) {
		exactCopy = copy;
		return this;
	}

	Fish level(int level) {
		minLevel = level;
		return this;
	}

	/** The weather this fish needs, or null when any will do. */
	public @Nullable Sky needsSky() {
		return needs;
	}

	public boolean custom() {
		return vanilla == null;
	}

	public int minLevel() {
		return minLevel;
	}

	public int minWarp() {
		return minWarp;
	}

	public int minCopy() {
		return minCopy;
	}

	public Set<Habitat> habitats() {
		return Set.copyOf(habitats);
	}

	public Set<Hour> hours() {
		return Set.copyOf(hours);
	}

	/** Whether this fish can be on the line at all at this spot. */
	public boolean canBite(Spot spot) {
		if (spot.level() < minLevel || spot.warp() < minWarp || spot.warp() > maxWarp) {
			return false;
		}
		if (!habitats.isEmpty() && !habitats.contains(spot.habitat())) {
			return false;
		}
		if (spot.depth() < minDepth || spot.depth() > maxDepth || !hours.isEmpty() && !hours.contains(spot.hour())) {
			return false;
		}
		if (needs != null && !spot.sky().atLeast(needs)) {
			return false;
		}
		if (exactCopy >= 0) {
			return spot.copy() == exactCopy;
		}
		return spot.copy() >= minCopy && (minCopy == 0 || spot.copy() != Depth.HEAVEN);
	}

	/** The weight of this fish in the pool at this spot, before bait: 0 when it cannot bite. */
	public double weightAt(Spot spot) {
		if (!canBite(spot)) {
			return 0;
		}
		double w = weight;
		if (likes != null && spot.sky() == likes) {
			w *= 3;
		}
		if (spot.shoal() && rarity.ordinal() >= Rarity.UNCOMMON.ordinal()) {
			w *= 1.5 + 0.25 * Math.min(4, rarity.ordinal());
		}
		return w;
	}
}
