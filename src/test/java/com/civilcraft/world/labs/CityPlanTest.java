package com.civilcraft.world.labs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/** A lab city's pieces never overlap, every lot fronts on the avenue, nobody has to jump on it and it finds the levellest ground of its square. */
class CityPlanTest {
	private static final int SEEDS = 300;

	@Test
	void theTableMatchesTheDrawings() throws IOException {
		for (CityPlan.Piece piece : CityPlan.all()) {
			JsonArray size = JsonParser.parseString(Files.readString(Path.of("structures", piece.spec() + ".json"), StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonArray("size");
			assertEquals(piece.sizeX() + " by " + piece.sizeZ(), size.get(0).getAsInt() + " by " + size.get(2).getAsInt(), piece.spec());
		}
	}

	private static boolean overlap(CityPlan.Placed a, CityPlan.Placed b) {
		return a.x() < b.x() + b.width() && b.x() < a.x() + a.width() && a.z() < b.z() + b.depth() && b.z() < a.z() + a.depth();
	}

	@Test
	void nothingOverlaps() {
		for (long seed = 0; seed < SEEDS; seed++) {
			CityPlan.City city = CityPlan.layout(seed);
			List<CityPlan.Placed> all = new ArrayList<>(city.pieces());
			all.addAll(city.street());
			for (int i = 0; i < all.size(); i++) {
				for (int j = i + 1; j < all.size(); j++) {
					assertFalse(overlap(all.get(i), all.get(j)), "seed " + seed + ": " + all.get(i) + " overlaps " + all.get(j));
				}
			}
		}
	}

	@Test
	void everythingStandsOnItsTerraceAndInsideTheCity() {
		for (long seed = 0; seed < SEEDS; seed++) {
			CityPlan.City city = CityPlan.layout(seed);
			List<CityPlan.Placed> all = new ArrayList<>(city.pieces());
			all.addAll(city.street());
			for (CityPlan.Placed each : all) {
				CityPlan.Terrace terrace = city.terraces().get(each.terrace());
				assertTrue(each.z() >= terrace.from() && each.z() + each.depth() - 1 <= terrace.to(), "seed " + seed + ": " + each + " hangs over " + terrace);
				assertTrue(each.x() >= -CityPlan.HALF && each.x() + each.width() - 1 <= CityPlan.HALF, "seed " + seed + ": " + each + " is out of the city");
			}
			assertEquals(city.from(), city.terraces().getFirst().from());
			assertEquals(city.to(), city.terraces().getLast().to());
		}
	}

	@Test
	void everyLotFrontsOnTheAvenueAndItsDoorIsFree() {
		for (long seed = 0; seed < SEEDS; seed++) {
			CityPlan.City city = CityPlan.layout(seed);
			int lots = 0;
			for (CityPlan.Placed piece : city.pieces()) {
				if (CityPlan.LOTS.stream().noneMatch(lot -> lot.spec().equals(piece.spec()))) {
					continue;
				}
				lots++;
				assertEquals(piece.x() < 0 ? 1 : 3, piece.rotation(), "seed " + seed + ": " + piece + " turns its back to the avenue");
				assertEquals(CityPlan.AVENUE + CityPlan.VERGE + 1, piece.x() < 0 ? -(piece.x() + piece.width() - 1) : piece.x());
				CityPlan.Placed door = new CityPlan.Placed("door", piece.x() < 0 ? -CityPlan.AVENUE - 1 : CityPlan.ROAD + 1, piece.z() + CityPlan.DOOR_FROM, 0, 4, CityPlan.DOOR_TO - CityPlan.DOOR_FROM + 1, 0);
				city.street().forEach(thing -> assertFalse(overlap(door, thing), thing + " stands in front of a door"));
			}
			assertEquals(lots, city.pieces().stream().map(CityPlan.Placed::spec).filter(spec -> CityPlan.LOTS.stream().anyMatch(lot -> lot.spec().equals(spec))).distinct().count());
			assertTrue(lots == 4 || lots == 6, "seed " + seed + " has " + lots + " lots");
		}
	}

	@Test
	void theRoadIsNeverClosed() {
		for (long seed = 0; seed < SEEDS; seed++) {
			CityPlan.City city = CityPlan.layout(seed);
			for (int z = city.avenueFrom(); z <= city.avenueTo(); z++) {
				int row = z;
				int open = 0;
				for (int x = -CityPlan.ROAD; x <= CityPlan.ROAD; x++) {
					int at = x;
					open += city.street().stream().noneMatch(thing -> thing.covers(at, row, 0)) ? 1 : 0;
				}
				assertTrue(open >= 4, "seed " + seed + ": row " + z + " has " + open + " free blocks of road");
			}
		}
	}

	@Test
	void aTurnedPieceCoversTheTurnedBlocks() {
		CityPlan.City city = CityPlan.layout(7);
		for (int turns = 0; turns < 4; turns++) {
			for (CityPlan.Placed piece : city.pieces()) {
				CityPlan.Placed turned = piece.turned(turns);
				for (int[] corner : new int[][] {{piece.x(), piece.z()}, {piece.x() + piece.width() - 1, piece.z()}, {piece.x(), piece.z() + piece.depth() - 1}}) {
					int[] at = CityPlan.turned(turns, corner[0], corner[1]);
					assertTrue(turned.covers(at[0], at[1], 0), piece + " turned " + turns);
				}
				assertEquals(piece.width() * piece.depth(), turned.width() * turned.depth());
			}
			int[] back = CityPlan.turned(-turns, CityPlan.turned(turns, 12, -30)[0], CityPlan.turned(turns, 12, -30)[1]);
			assertEquals(12, back[0]);
			assertEquals(-30, back[1]);
		}
	}

	@Test
	void oneCityInThreeHasTheRingHallAndTheOthersACrater() {
		int halls = 0;
		for (long seed = 0; seed < 600; seed++) {
			CityPlan.City city = CityPlan.layout(seed);
			assertEquals(CityPlan.hasHall(seed), city.hall());
			assertEquals(city.hall(), city.piece(CityPlan.RING_HALL) != null);
			assertEquals(!city.hall(), city.piece(CityPlan.CRATER) != null);
			assertNotNull(city.piece(CityPlan.GATE));
			assertNotNull(city.piece(CityPlan.SQUARE));
			assertEquals(4, city.pieces().stream().filter(piece -> piece.spec().equals(CityPlan.TOWER.spec())).count());
			halls += city.hall() ? 1 : 0;
		}
		assertTrue(halls > 150 && halls < 250, halls + " of 600 cities have a ring hall");
		assertNotEquals(CityPlan.layout(1), CityPlan.layout(2));
	}

	@Test
	void nobodyHasToJumpOnTheAvenue() {
		for (long seed = 0; seed < 60; seed++) {
			CityPlan.City city = CityPlan.layout(seed);
			List<int[]> hill = new ArrayList<>();
			for (CityPlan.Terrace terrace : city.terraces()) {
				// Land that falls away faster than a city can follow.
				hill.add(new int[] {100 - (terrace.from() - city.from()) / 5, 100 - (terrace.to() - city.from()) / 5});
			}
			int[] levels = CityLand.levels(hill, new int[hill.size()]);
			for (int i = 1; i < levels.length; i++) {
				assertTrue(Math.abs(levels[i] - levels[i - 1]) <= CityLand.CLIMB, "seed " + seed + ": terraces at " + java.util.Arrays.toString(levels));
			}
			long before = Math.round(CityLand.level(city, levels, city.from()) * 2);
			for (int row = city.from() + 1; row <= city.to(); row++) {
				long half = Math.round(CityLand.level(city, levels, row) * 2);
				assertTrue(Math.abs(half - before) <= 1, "seed " + seed + ": the avenue jumps in row " + row);
				before = half;
			}
		}
	}

	@Test
	void theLandOutsideStaysAsItIs() {
		CityPlan.City city = CityPlan.layout(3);
		int[] levels = new int[city.terraces().size()];
		java.util.Arrays.fill(levels, 70);
		assertEquals(70, CityLand.target(city, levels, 0, 0, 91));
		assertEquals(91, CityLand.target(city, levels, CityPlan.HALF + CityLand.BLEND, 0, 91));
		int before = 70;
		for (int out = 0; out <= CityLand.BLEND; out++) {
			int at = CityLand.target(city, levels, CityPlan.HALF + out, 0, 91);
			assertTrue(at >= before && at - before <= 2, "the bank jumps from " + before + " to " + at);
			before = at;
		}
	}

	@Test
	void aTerraceIsNeverPutUnderTheWaterNextToIt() {
		int[] levels = CityLand.levels(List.of(new int[] {60, 61, 60}, new int[] {58, 58, 59}), new int[] {63, 63});
		assertTrue(levels[0] >= 63 && levels[1] >= 63, java.util.Arrays.toString(levels));
	}

	@Test
	void aCityFindsTheOneLevelPlaceInItsSquare() {
		CityPlan.City city = CityPlan.layout(5);
		// Hills everywhere but for a plain round 600, -300.
		java.util.function.IntBinaryOperator land = (x, z) -> {
			double off = Math.max(0, Math.hypot(x - 600, z + 300) - 260);
			return (int) (70 + Math.min(1, off / 200) * 24 * (Math.sin(x / 31.0) + Math.sin(z / 27.0)));
		};
		List<CitySpots.Spot> spots = CitySpots.find(city, land, 40, -900, -900, 900, 900, 0, 5000, at -> true, 4);
		assertFalse(spots.isEmpty(), "no ground was found");
		assertTrue(Math.hypot(spots.getFirst().x() - 600, spots.getFirst().z() + 300) < 200, "it went to " + spots.getFirst());
		// Home is in the south, so a city that lies north and south has its gate there.
		assertNotEquals(0, spots.getFirst().turn());
		assertTrue(CitySpots.find(city, (x, z) -> 40, 63, -900, -900, 900, 900, 0, 0, at -> true, 4).isEmpty(), "a city stands in the sea");
		assertTrue(CitySpots.find(city, land, 40, -900, -900, 900, 900, 0, 0, at -> at[0] < -500, 4).stream().allMatch(spot -> spot.x() < -500), "it stands where it may not");
	}

	@Test
	void citiesAreRare() {
		int cities = 0;
		for (int x = -10; x < 10; x++) {
			for (int z = -10; z < 10; z++) {
				cities += LabCities.chosen(99, x, z) != null ? 1 : 0;
			}
		}
		assertTrue(cities > 100 && cities < 180, cities + " cities in 400 squares");
	}
}
