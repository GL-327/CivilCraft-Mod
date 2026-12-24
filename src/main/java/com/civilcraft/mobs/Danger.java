package com.civilcraft.mobs;

import java.util.ArrayList;
import java.util.List;
import java.util.function.DoubleSupplier;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;

/**
 * Rings by distance from world spawn: where fast travel unlocks, which band a boss belongs to, what an event's mobs level at.
 * They no longer decide how strong a wild mob is or whether it is tiered: that is the nearest player's level and the warp
 * (see {@link SpawnLevel#open} and {@link TierOdds}). Only the Capitol Lands still matter to wild mobs, which never tier there.
 */
public final class Danger {
	/** {@code from} is where the ring starts; the level of an event's mobs rises across it. */
	public record Ring(int index, String name, double from, int minLevel, int maxLevel) {
	}

	public static final List<Ring> RINGS = List.of(
		new Ring(0, "Capitol Lands", 0, 1, 1),
		new Ring(1, "Ring I", 400, 1, 10),
		new Ring(2, "Ring II", 1_500, 10, 25),
		new Ring(3, "Ring III", 3_000, 25, 45),
		new Ring(4, "Frontier", 6_000, 45, 60));

	/** The frontier keeps climbing until this far past its start. */
	private static final double FRONTIER_DEPTH = 4_000;
	private static final int LEVEL_JITTER = 2;
	/** How the level climbs across a ring: above 1 keeps the low levels longer. */
	static final double LEVEL_EASE = 1.4;
	private static final List<DoubleSupplier> TIER_BONUSES = new ArrayList<>();

	/** Extra chance (0 to 1) added to every wild mob's tier chance; the Great Hunt raises it by 0.1. The Capitol Lands stay calm. */
	private static double tierBonus;

	private Danger() {
	}

	/** Seasons and crises add to the chance of a tiered spawn (0.05 is five points). */
	public static void addTierBonus(DoubleSupplier bonus) {
		TIER_BONUSES.add(bonus);
	}

	public static void setTierBonus(double bonus) {
		tierBonus = bonus;
	}

	public static double tierBonus() {
		return tierBonus;
	}

	public static Ring ring(double distance) {
		Ring found = RINGS.getFirst();
		for (Ring ring : RINGS) {
			if (distance >= ring.from()) {
				found = ring;
			}
		}
		return found;
	}

	/** Half the width of the overworld's border, which is what the other dimensions answer to as well. */
	public static double borderRadius(ServerLevel level) {
		return level.getServer().overworld().getWorldBorder().getSize() / 2;
	}

	/** Horizontal distance to world spawn, in overworld blocks (the Nether counts eight to one). */
	public static double distance(ServerLevel level, BlockPos pos) {
		BlockPos spawn = level.getRespawnData().globalPos().pos();
		double scale = level.dimensionType().coordinateScale();
		double dx = pos.getX() * scale - spawn.getX(), dz = pos.getZ() * scale - spawn.getZ();
		return Math.sqrt(dx * dx + dz * dz);
	}

	public static int level(double distance, RandomSource random) {
		Ring ring = ring(distance);
		int level = (int) Math.round(baseLevel(distance));
		level += random.nextInt(LEVEL_JITTER * 2 + 1) - LEVEL_JITTER;
		return Math.clamp(level, ring.minLevel(), ring.maxLevel());
	}

	/** The level the ground alone gives, before any spread: it rises linearly across the ring. */
	public static double baseLevel(double distance) {
		Ring ring = ring(distance);
		double end = ring.index() + 1 < RINGS.size() ? RINGS.get(ring.index() + 1).from() : ring.from() + FRONTIER_DEPTH;
		double t = Math.clamp((distance - ring.from()) / (end - ring.from()), 0, 1);
		// Eased: a ring's top levels only come near its far edge, so most of a ring is at its lower levels.
		return ring.minLevel() + Math.pow(t, LEVEL_EASE) * (ring.maxLevel() - ring.minLevel());
	}

	/** True inside the Capitol Lands, where wild mobs are never tiered. */
	public static boolean inCapitolLands(double distance) {
		return ring(distance).index() == 0;
	}

	/** What seasons, crises and the Great Hunt add to a wild mob's chance of a tier. */
	public static double totalBonus() {
		double total = tierBonus;
		for (DoubleSupplier bonus : TIER_BONUSES) {
			total += bonus.getAsDouble();
		}
		return total;
	}
}
