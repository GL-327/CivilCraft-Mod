package com.civilcraft.world.labs;

import java.util.ArrayList;
import java.util.List;
import java.util.SplittableRandom;

/**
 * Where the wrecked labs stand, fixed by the world seed: rings round the Capitol the way strongholds ring the world's middle.
 * Three at about 2,000 blocks, six at about 5,000 and ten at about 10,000, spread evenly round each ring with a little wander.
 */
public final class LabRings {
	static final int[] COUNTS = {3, 6, 10};
	static final int[] RADII = {2_000, 5_000, 10_000};
	/** How far a lab may stand from its ring, as a share of the ring's radius. */
	static final double SPREAD = 0.08;
	/** How far round from its even place a lab may wander, as a share of the gap to the next. */
	static final double WANDER = 0.3;
	static final List<String> SPECS = List.of("lab_wreck_a", "lab_wreck_b", "lab_wreck_c");

	/** One lab's place. {@code ring} counts from 1. */
	public record Spot(String key, int ring, int x, int z, String spec, int rotation) {
	}

	private LabRings() {
	}

	public static List<Spot> spots(long seed, int centreX, int centreZ) {
		SplittableRandom random = new SplittableRandom(seed ^ 0x1AB5_7A71_0000_0001L);
		List<Spot> spots = new ArrayList<>();
		for (int ring = 0; ring < COUNTS.length; ring++) {
			int count = COUNTS[ring];
			double gap = Math.PI * 2 / count;
			double start = random.nextDouble() * Math.PI * 2;
			for (int i = 0; i < count; i++) {
				double angle = start + gap * i + (random.nextDouble() - 0.5) * gap * WANDER;
				double distance = RADII[ring] * (1 + (random.nextDouble() * 2 - 1) * SPREAD);
				String spec = SPECS.get(random.nextInt(SPECS.size()));
				int rotation = random.nextInt(4);
				spots.add(new Spot("r" + (ring + 1) + "_" + i, ring + 1, centreX + (int) Math.round(Math.cos(angle) * distance),
					centreZ + (int) Math.round(Math.sin(angle) * distance), spec, rotation));
			}
		}
		return spots;
	}
}
