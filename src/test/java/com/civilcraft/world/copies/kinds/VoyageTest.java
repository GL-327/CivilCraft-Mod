package com.civilcraft.world.copies.kinds;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.content.ItemContent;
import com.civilcraft.items.TestItems;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.piece.Liner;
import com.civilcraft.world.copies.piece.SetPiece;
import java.util.HashSet;
import java.util.Random;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The sea of B12: where the isles are, that the way in is dry and joined to the ship by a pier, and that a column is the same whenever it is made. */
class VoyageTest {
	private static final long SEED = 812_334_551L;
	private static final int MIN_Y = -64;
	private static final int HEIGHT = 384;

	@BeforeAll
	static void content() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
	}

	private static Land sea() {
		return new Voyage().land(SEED, null);
	}

	@Test
	void theWayInIsDryLevelAndJoinedToTheLinerByAPier() {
		Land land = sea();
		Voyage voyage = new Voyage();
		BlockPos arrival = voyage.arrivalHint();
		assertNotNull(arrival, "the way in is named");
		int ground = land.surface(arrival.getX(), arrival.getZ());
		assertTrue(ground > land.seaLevel(), "dry: " + ground + " over " + land.seaLevel());
		SetPiece liner = land.pieces().getFirst();
		int pier = liner.x - Liner.LENGTH / 2 + Liner.GANGWAY, deck = Liner.FLOOR[1];
		assertEquals(liner.base + deck, ground, "the isle is as high as the first deck's floor");
		for (int dx = -12; dx <= 12; dx += 6) {
			for (int dz = -12; dz <= 12; dz += 6) {
				assertEquals(ground, land.surface(arrival.getX() + dx, arrival.getZ() + dz), "level round the way in");
				BlockState[] column = Columns.one(land, arrival.getX() + dx, arrival.getZ() + dz, MIN_Y, HEIGHT);
				assertFalse(column[ground - MIN_Y].isAir() && !column[ground - 1 - MIN_Y].isAir() == false, "something to stand on");
			}
		}
		for (int z = liner.z - Liner.PIER_END; z <= liner.z - 51; z++) {
			BlockState[] column = Columns.one(land, pier, z, MIN_Y, HEIGHT);
			assertFalse(column[liner.base + deck - MIN_Y].isAir(), "a plank under the first step at " + z);
			assertTrue(column[liner.base + deck + 1 - MIN_Y].isAir() && column[liner.base + deck + 2 - MIN_Y].isAir(), "room to walk at " + z);
		}
	}

	@Test
	void thereAreFourKindsOfWaterAndIslesToWalkOn() {
		Land land = sea();
		Set<Integer> seen = new HashSet<>();
		int dry = 0, wading = 0, total = 0;
		Random random = new Random(4);
		for (int i = 0; i < 4000; i++) {
			int x = random.nextInt(5000) - 2500, z = random.nextInt(5000) - 2500;
			seen.add(land.biome(x, z));
			int y = land.surface(x, z);
			dry += y > land.seaLevel() ? 1 : 0;
			wading += y <= land.seaLevel() && y >= land.seaLevel() - 3 ? 1 : 0;
			total++;
		}
		assertEquals(Set.of(0, 1, 2, 3), seen);
		assertTrue(dry * 100 >= total * 8 && dry * 100 <= total * 45, "isles are a fair share of the sea: " + dry + " of " + total);
		assertTrue(wading * 100 >= total * 3, "sandbars to wade along: " + wading + " of " + total);
	}

	@Test
	void everyColumnIsTheSameWheneverItIsMadeAndTheSeaIsWholeWater() {
		Land one = sea(), other = sea();
		Random random = new Random(9);
		int checked = 0;
		for (int i = 0; i < 600; i++) {
			int x = random.nextInt(3000) - 1500, z = random.nextInt(3000) - 1500;
			BlockState[] a = Columns.one(one, x, z, MIN_Y, HEIGHT), b = Columns.one(other, x, z, MIN_Y, HEIGHT);
			assertArrayEquals(a, b, "column " + x + " " + z);
			int top = one.surface(x, z);
			assertFalse(a[top - MIN_Y].isAir(), "ground where surface says at " + x + " " + z);
			if (top < one.seaLevel() - 1 && !one.pieces().getFirst().covers(x, z)) {
				for (int y = top + 1; y < one.seaLevel(); y++) {
					assertTrue(a[y - MIN_Y].is(Blk.of("water").getBlock()) || !a[y - MIN_Y].isAir(), "no air pocket under the sea at " + x + " " + y + " " + z);
				}
				checked++;
			}
		}
		assertTrue(checked > 100, "enough sea was looked at: " + checked);
	}
}
