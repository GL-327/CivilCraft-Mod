package com.civilcraft.fishing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.fishing.Water.Habitat;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import com.civilcraft.fishing.Water.Spot;
import com.civilcraft.world.tunnel.Depth;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class FishTableTest {
	private static Spot spot(Habitat habitat, int depth, Hour hour, Sky sky, int warp, int copy, int level) {
		return new Spot(habitat, depth, hour, sky, warp, copy, level, false);
	}

	private static Set<String> ids(Spot spot) {
		Set<String> ids = new HashSet<>();
		FishTable.pool(spot, fish -> 1).forEach(entry -> ids.add(entry.fish().id));
		return ids;
	}

	@Test
	void everySpeciesIsSoundAndUnique() {
		Set<String> seen = new HashSet<>();
		for (Fish fish : FishCatalog.all()) {
			assertTrue(seen.add(fish.id), "two species called " + fish.id);
			assertTrue(fish.minCm < fish.maxCm, fish.id);
			assertTrue(fish.minKg > 0 && fish.minKg < fish.maxKg, fish.id);
			assertTrue(fish.weight > 0 && fish.value > 0, fish.id);
			if (fish.custom()) {
				assertFalse(fish.lore.isBlank(), fish.id + " needs a line");
				assertFalse(fish.lore.contains("—") || fish.lore.contains("–"), fish.id);
			}
		}
		assertTrue(FishCatalog.custom().size() >= 40, "many more catches than the four that were always here");
	}

	@Test
	void everySpeciesCanBiteSomewhere() {
		for (Fish fish : FishCatalog.all()) {
			boolean found = false;
			for (Habitat habitat : Habitat.values()) {
				for (Hour hour : Hour.values()) {
					for (Sky sky : Sky.values()) {
						for (int copy : new int[] {0, 20, 40, 60, 100, Depth.HEAVEN}) {
							for (int depth : new int[] {1, 3, 6, 10, 20}) {
								found |= fish.canBite(spot(habitat, depth, hour, sky, 100, copy, 99));
							}
						}
					}
				}
			}
			assertTrue(found, fish.id + " can never be caught");
		}
	}

	@Test
	void waterKindDecidesWhatBites() {
		Set<String> river = ids(spot(Habitat.RIVER, 3, Hour.DAY, Sky.CLEAR, 0, 0, 1));
		Set<String> sea = ids(spot(Habitat.SEA, 3, Hour.DAY, Sky.CLEAR, 0, 0, 1));
		assertTrue(river.contains("river_minnow") && river.contains("salmon"));
		assertFalse(river.contains("herring") || river.contains("cod"));
		assertTrue(sea.contains("herring") && sea.contains("cod") && sea.contains("flounder"));
		assertFalse(sea.contains("river_minnow") || sea.contains("pufferfish"));
		assertTrue(ids(spot(Habitat.WARM_SEA, 3, Hour.DAY, Sky.CLEAR, 0, 0, 1)).contains("tropical_fish"));
		assertTrue(ids(spot(Habitat.CAVE, 2, Hour.DAY, Sky.CLEAR, 0, 0, 1)).contains("cave_loach"));
	}

	@Test
	void depthTimeAndWeatherGateSpecies() {
		assertFalse(ids(spot(Habitat.DEEP_SEA, 3, Hour.DAY, Sky.CLEAR, 0, 0, 50)).contains("tuna"));
		assertTrue(ids(spot(Habitat.DEEP_SEA, 7, Hour.DAY, Sky.CLEAR, 0, 0, 50)).contains("tuna"));
		assertFalse(ids(spot(Habitat.DEEP_SEA, 7, Hour.NIGHT, Sky.CLEAR, 0, 0, 50)).contains("tuna"));
		assertFalse(ids(spot(Habitat.DEEP_SEA, 7, Hour.DAY, Sky.RAIN, 0, 0, 50)).contains("oarfish"));
		assertTrue(ids(spot(Habitat.DEEP_SEA, 7, Hour.DAY, Sky.STORM, 0, 0, 50)).contains("oarfish"));
		assertTrue(ids(spot(Habitat.SEA, 3, Hour.DAY, Sky.CLEAR, 0, 0, 50)).contains("flounder"));
		assertFalse(ids(spot(Habitat.SEA, 12, Hour.DAY, Sky.CLEAR, 0, 0, 50)).contains("flounder"));
	}

	@Test
	void skillLevelOpensTheBetterCatches() {
		Set<String> low = ids(spot(Habitat.RIVER, 5, Hour.DUSK, Sky.CLEAR, 0, 0, 1));
		Set<String> high = ids(spot(Habitat.RIVER, 5, Hour.DUSK, Sky.CLEAR, 0, 0, 30));
		assertFalse(low.contains("pike") || low.contains("catfish"));
		assertTrue(high.contains("pike") && high.contains("catfish") && high.contains("sturgeon"));
		assertTrue(high.containsAll(low));
	}

	@Test
	void warpAndCopiesBringTheOddOnes() {
		assertFalse(ids(spot(Habitat.RIVER, 3, Hour.DAY, Sky.CLEAR, 0, 0, 50)).contains("twinned_perch"));
		Set<String> warped = ids(spot(Habitat.RIVER, 3, Hour.DAY, Sky.CLEAR, 60, 0, 50));
		assertTrue(warped.contains("twinned_perch") && warped.contains("static_trout") && warped.contains("reversed_carp"));
		assertFalse(warped.contains("unfinished_bass"));
		Set<String> deep = ids(spot(Habitat.RIVER, 3, Hour.DAY, Sky.CLEAR, 100, 70, 50));
		assertTrue(deep.contains("unfinished_bass") && deep.contains("placeholder_pike"));
		assertFalse(deep.contains("the_fish"));
		assertTrue(ids(spot(Habitat.RIVER, 3, Hour.DAY, Sky.CLEAR, 100, 110, 50)).contains("the_fish"));
	}

	@Test
	void theHalfCopyHasItsOwnFishAndNoneOfTheDeepOnes() {
		Set<String> heaven = ids(spot(Habitat.RIVER, 3, Hour.DAY, Sky.CLEAR, 40, Depth.HEAVEN, 99));
		assertTrue(heaven.contains("mint_koi"));
		assertFalse(heaven.contains("the_fish") || heaven.contains("echo_eel"));
		assertFalse(ids(spot(Habitat.RIVER, 3, Hour.DAY, Sky.CLEAR, 0, 0, 99)).contains("mint_koi"));
	}

	@Test
	void shoalsAndWeatherShiftTheOdds() {
		Spot plain = spot(Habitat.RIVER, 4, Hour.DAWN, Sky.CLEAR, 0, 0, 30);
		Spot shoal = new Spot(plain.habitat(), plain.depth(), plain.hour(), plain.sky(), plain.warp(), plain.copy(), plain.level(), true);
		Fish pike = FishCatalog.byId("pike");
		assertTrue(FishTable.chance(FishTable.pool(shoal, f -> 1), pike) > FishTable.chance(FishTable.pool(plain, f -> 1), pike));
		Spot rain = new Spot(Habitat.RIVER, 4, Hour.DAY, Sky.RAIN, 0, 0, 30, false);
		Spot dry = new Spot(Habitat.RIVER, 4, Hour.DAY, Sky.CLEAR, 0, 0, 30, false);
		Fish rainbow = FishCatalog.byId("rainbow_trout");
		assertTrue(FishTable.chance(FishTable.pool(rain, f -> 1), rainbow) > 2 * FishTable.chance(FishTable.pool(dry, f -> 1), rainbow));
	}

	@Test
	void aBiasOfZeroDrivesAFishOffAndPicksFollowTheRoll() {
		Spot sea = spot(Habitat.SEA, 3, Hour.DAY, Sky.CLEAR, 0, 0, 1);
		List<FishTable.Entry> pool = FishTable.pool(sea, fish -> fish.id.equals("cod") ? 0 : 1);
		assertTrue(pool.stream().noneMatch(entry -> entry.fish().id.equals("cod")));
		assertNotNull(FishTable.pick(pool, 0));
		assertEquals(pool.get(pool.size() - 1).fish(), FishTable.pick(pool, 1));
		assertEquals(pool.get(0).fish(), FishTable.pick(pool, 0));
		assertNull(FishTable.pick(List.of(), 0.5));
		double sum = 0;
		for (FishTable.Entry entry : pool) {
			sum += FishTable.chance(pool, entry.fish());
		}
		assertEquals(1, sum, 1e-9);
	}

	@Test
	void partsOfTheDay() {
		assertEquals(Hour.DAWN, Hour.of(23_000));
		assertEquals(Hour.DAWN, Hour.of(500));
		assertEquals(Hour.DAY, Hour.of(6_000));
		assertEquals(Hour.DUSK, Hour.of(12_000));
		assertEquals(Hour.NIGHT, Hour.of(18_000));
		assertEquals(Hour.DAY, Hour.of(24_000 * 5L + 6_000));
	}
}
