package com.civilcraft.world.copies;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.land.Column;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

class BanksTest {
	private static BlockState grass, dirt, stone, water, snow, log, air;

	@BeforeAll
	static void blocks() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
		grass = Blocks.GRASS_BLOCK.defaultBlockState();
		dirt = Blocks.DIRT.defaultBlockState();
		stone = Blocks.STONE.defaultBlockState();
		water = Blocks.WATER.defaultBlockState();
		snow = Blocks.SNOW.defaultBlockState();
		log = Blocks.OAK_LOG.defaultBlockState();
		air = Blocks.AIR.defaultBlockState();
	}

	/** Stone up to 46, three of dirt and grass at 50. */
	private static Column meadow() {
		Column column = new Column(0, 128);
		column.clear();
		column.fill(0, 46, stone);
		column.fill(47, 49, dirt);
		column.set(50, grass);
		return column;
	}

	@Test
	void howFarTheNearestFootingIs() {
		Banks.Field field = Banks.measure(9, 7, (x, z) -> x == 2 && z == 3);
		assertEquals(0, field.at(2, 3));
		assertEquals(3, field.at(5, 3), 0.001);
		assertEquals(4, field.at(2, -1), 0.001);
		assertEquals(5, field.at(5, 7), 0.5, "three across and four down");
		assertTrue(field.at(2 + Banks.REACH + 1, 3) > Banks.REACH);
		assertTrue(field.at(-Banks.REACH - 5, 3) > Banks.REACH, "nothing is known that far out");
	}

	@Test
	void nothingIsNearASpecWithoutAFooting() {
		assertTrue(Banks.measure(4, 4, (x, z) -> false).at(1, 1) > Banks.REACH);
	}

	@Test
	void theSlopeStartsAtTheFloorAndEndsOnTheLand() {
		for (int natural = 20; natural <= 140; natural += 5) {
			assertEquals(80, Banks.height(80, natural, 1, 0), "the first block out is level with the floor");
			assertEquals(natural, Banks.height(80, natural, Banks.REACH, 0), "the last one is where the land was");
			int before = 80;
			for (int out = 1; out <= Banks.REACH; out++) {
				int now = Banks.height(80, natural, out, 0);
				assertTrue(natural < 80 ? now <= before : now >= before, "it never turns back");
				assertTrue(Math.abs(now - before) <= Math.max(2, Math.abs(natural - 80) / 8), "no step in it is a wall");
				before = now;
			}
		}
	}

	@Test
	void raisedGroundKeepsItsSkinAndItsSnow() {
		Column column = meadow();
		column.set(51, snow);
		Banks.move(column, 50, 60, true);
		assertEquals(snow, column.get(61));
		assertEquals(grass, column.get(60));
		assertEquals(dirt, column.get(57));
		assertEquals(stone, column.get(56));
		assertEquals(stone, column.get(50));
		assertEquals(air, column.get(62));
	}

	@Test
	void cutGroundKeepsItsSkinAndWhatStandsOnItGoesOrStays() {
		Column column = meadow();
		column.fill(51, 55, log);
		Banks.move(column, 50, 40, true);
		assertEquals(grass, column.get(40));
		assertEquals(dirt, column.get(37));
		assertEquals(stone, column.get(36));
		assertEquals(log, column.get(41));
		assertEquals(log, column.get(45));
		assertEquals(air, column.get(46));
		assertEquals(air, column.get(55));

		column = meadow();
		column.fill(51, 55, log);
		Banks.move(column, 50, 50, false);
		assertEquals(grass, column.get(50));
		assertEquals(air, column.get(51));
		assertEquals(air, column.get(55));
	}

	@Test
	void theSeaRunsIntoACut() {
		Column column = meadow();
		column.fill(51, 63, water);
		Banks.move(column, 50, 45, true);
		assertEquals(grass, column.get(45));
		assertEquals(water, column.get(46));
		assertEquals(water, column.get(50));
		Banks.move(column, 45, 70, true);
		assertEquals(grass, column.get(70));
		assertEquals(stone, column.get(63), "an island has no water in it");
		assertEquals(air, column.get(71));
	}

	@Test
	void theGroundIsFoundUnderAHoleAndBesideASpire() {
		Column column = meadow();
		assertEquals(50, Banks.ground(column, 50));
		assertEquals(50, Banks.ground(column, 48));
		assertEquals(50, Banks.ground(column, 60));
		column.fill(51, 90, stone);
		assertEquals(50, Banks.ground(column, 50), "a spire is no ground");
		column.fill(20, 90, air);
		assertEquals(19, Banks.ground(column, 50));
		column.fill(0, 19, air);
		assertTrue(Banks.ground(column, 50) < 0);
	}
}
