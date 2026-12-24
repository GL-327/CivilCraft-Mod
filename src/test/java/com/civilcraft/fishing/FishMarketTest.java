package com.civilcraft.fishing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.fishing.Water.Habitat;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import com.civilcraft.fishing.Water.Spot;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class FishMarketTest {
	private static final double CASTS_PER_HOUR = 240;

	/** Fishing Speed a player of this level plausibly has, tackle included. */
	private static double speed(int level) {
		return Math.min(120, 10 + 1.4 * level);
	}

	private static double meanValueFactor(int level) {
		double bonus = Math.min(0.3, level * 0.004) + 0.05;
		double sum = 0;
		for (int i = 0; i <= 100; i++) {
			sum += Sizing.valueFactor(Sizing.roll(FishCatalog.byId("pike"), i / 100.0, 0.5, bonus));
		}
		return sum / 101;
	}

	/** Coins an hour from one spot with every fish sold at the kitchens, saturation included. */
	private static double hourly(Spot spot, int level) {
		List<FishTable.Entry> pool = FishTable.pool(spot, f -> 1);
		double casts = CASTS_PER_HOUR * (1 + speed(level) / 100);
		double total = FishTable.total(pool);
		double mean = meanValueFactor(level);
		double income = 0;
		for (FishTable.Entry entry : pool) {
			double count = casts * entry.weight() / total;
			double unit = entry.fish().value * mean * FishMarket.PRICE_SCALE;
			income += entry.fish().vanilla == null ? FishMarket.revenue(unit, count) : 0;
		}
		return income;
	}

	private static List<Double> spots(int level) {
		List<Double> all = new ArrayList<>();
		for (Habitat habitat : Habitat.values()) {
			for (Hour hour : Hour.values()) {
				all.add(hourly(new Spot(habitat, 9, hour, Sky.CLEAR, 0, 0, level, false), level));
			}
		}
		return all;
	}

	@Test
	void anHourOfFishingPaysAboutWhatAnHourOfMiningDoes() {
		StringBuilder report = new StringBuilder();
		for (int level : new int[] {1, 10, 20, 30, 45, 60}) {
			List<Double> spots = spots(level);
			double average = spots.stream().mapToDouble(Double::doubleValue).average().orElse(0);
			double best = spots.stream().mapToDouble(Double::doubleValue).max().orElse(0);
			double target = FishMarket.miningPerHour(level);
			report.append(String.format("L%d avg %.0f best %.0f target %.0f%n", level, average, best, target));

			assertTrue(average >= target * 0.75, report.toString());
			assertTrue(average <= target * 1.3, report.toString());
			assertTrue(best <= target * 2.2, report.toString());
		}
	}

	@Test
	void sellingTheSameFishOverAndOverPaysLess() {
		Fish perch = FishCatalog.byId("perch");
		Sizing.Size size = new Sizing.Size(30, 800, 0.5);
		long first = FishMarket.price(perch, size, 0);
		assertEquals(Math.round(perch.value * FishMarket.PRICE_SCALE), first);
		assertEquals(Math.round(first / 2.0), FishMarket.price(perch, size, 20), 1);
		assertTrue(FishMarket.price(perch, size, 200) * 8 < first);
		assertTrue(FishMarket.price(perch, size, 200) >= 1);
		double many = 0;
		for (int sold = 0; sold < 1000; sold++) {
			many += FishMarket.price(perch, size, sold);
		}
		assertTrue(many < first * 120, "a thousand perch must not pay a thousand times");
	}

	@Test
	void bigFishArePaidMoreThanSmallOnes() {
		Fish pike = FishCatalog.byId("pike");
		assertTrue(FishMarket.price(pike, Sizing.roll(pike, 0.9, 0.5, 0), 0) > FishMarket.price(pike, Sizing.roll(pike, 0.1, 0.5, 0), 0) * 2);
	}

	@Test
	void theDailyLimitGrowsWithLevelAndKeepsRoomForOrders() {
		long last = 0;
		for (int level = 1; level <= 100; level += 9) {
			long limit = FishMarket.dailyLimit(level);
			assertTrue(limit > last);
			assertTrue(FishMarket.salesLimit(level) < limit);
			last = limit;
		}
		assertEquals(FishMarket.miningPerHour(30) * 6, FishMarket.dailyLimit(30));
		assertTrue(FishMarket.miningPerHour(60) > FishMarket.miningPerHour(30) && FishMarket.miningPerHour(60) < FishMarket.miningPerHour(30) * 1.4);
	}

	@Test
	void ordersAreSteadyAndCannotOutpayTheirShare() {
		for (int level : new int[] {1, 10, 30, 60}) {
			for (long seed = 0; seed < 200; seed++) {
				List<FishOrders.Order> first = FishOrders.generate(seed, level);
				assertEquals(first.stream().map(o -> o.fish).toList(), FishOrders.generate(seed, level).stream().map(o -> o.fish).toList());
				assertEquals(FishOrders.PER_DAY, first.size());
				long sum = 0;
				for (FishOrders.Order order : first) {
					Fish fish = FishCatalog.byId(order.fish);
					assertTrue(fish.minLevel() <= level && order.minCm >= fish.minCm && order.minCm < fish.maxCm);
					assertTrue(order.count >= 1 && order.count <= 3 && order.coins > 0);
					sum += order.coins;
				}
				assertTrue(sum <= FishMarket.dailyLimit(level) * FishOrders.LIMIT_SHARE + 3, "orders pay " + sum + " at level " + level);
				assertEquals(3, first.stream().map(o -> o.fish).distinct().count());
			}
		}
	}

	@Test
	void ordersNeverAskForWhatOnlyWarpOrStormsBring() {
		for (Fish fish : FishOrders.eligible(99)) {
			assertTrue(fish.needsSky() == null && fish.group != Fish.Group.ODD, fish.id);
		}
		assertFalse(FishOrders.eligible(99).isEmpty());
	}
}
