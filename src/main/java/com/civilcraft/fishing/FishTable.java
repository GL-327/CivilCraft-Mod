package com.civilcraft.fishing;

import com.civilcraft.fishing.Water.Spot;
import java.util.ArrayList;
import java.util.List;
import java.util.function.ToDoubleFunction;
import org.jspecify.annotations.Nullable;

/** What can be on the line at a spot, and which of it a roll lands on. */
public final class FishTable {
	/** One fish in the pool and the weight it has there. */
	public record Entry(Fish fish, double weight) {
	}

	private FishTable() {
	}

	/** Every fish that can bite at this spot. {@code bias} is the tackle's say: 1 leaves a fish alone, 0 drives it off. */
	public static List<Entry> pool(Spot spot, ToDoubleFunction<Fish> bias) {
		List<Entry> pool = new ArrayList<>();
		for (Fish fish : FishCatalog.all()) {
			double weight = fish.weightAt(spot) * Math.max(0, bias.applyAsDouble(fish));
			if (weight > 0) {
				pool.add(new Entry(fish, weight));
			}
		}
		return pool;
	}

	public static double total(List<Entry> pool) {
		double total = 0;
		for (Entry entry : pool) {
			total += entry.weight();
		}
		return total;
	}

	/** The fish a roll between 0 and 1 lands on, or null when the pool is empty. */
	public static @Nullable Fish pick(List<Entry> pool, double roll) {
		double target = Math.clamp(roll, 0, 1) * total(pool);
		for (Entry entry : pool) {
			target -= entry.weight();
			if (target < 0) {
				return entry.fish();
			}
		}
		return pool.isEmpty() ? null : pool.get(pool.size() - 1).fish();
	}

	/** The chance a bite is this fish, 0 to 1. */
	public static double chance(List<Entry> pool, Fish fish) {
		double total = total(pool);
		for (Entry entry : pool) {
			if (entry.fish() == fish) {
				return total <= 0 ? 0 : entry.weight() / total;
			}
		}
		return 0;
	}

	/** The average list price of one bite, scaled for size at the middle of the range. Used to keep the economy honest. */
	public static double expectedValue(List<Entry> pool) {
		double total = total(pool);
		if (total <= 0) {
			return 0;
		}
		double sum = 0;
		for (Entry entry : pool) {
			sum += entry.weight() * entry.fish().value;
		}
		return sum / total;
	}
}
