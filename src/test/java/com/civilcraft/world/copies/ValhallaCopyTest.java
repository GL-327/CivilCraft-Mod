package com.civilcraft.world.copies;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.CustomItems;
import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import com.civilcraft.mobs.boss.file.BossFile;
import com.civilcraft.mobs.boss.file.BossFiles;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** G2 Valhalla loads whole: its content registers, its keeper has a file, its land has its four biomes and its places exist as specs. */
class ValhallaCopyTest {
	@BeforeAll
	static void load() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
	}

	@AfterAll
	static void clear() {
		TestItems.reset();
	}

	private static Copy g2() {
		Copy copy = Copies.byLabel("G2");
		assertNotNull(copy, "G2 is registered");
		return copy;
	}

	@Test
	void itIsTheLastCopyOnLineTwoAndHasTheDesignedParts() {
		Copy copy = g2();
		assertEquals("Valhalla", copy.name);
		assertEquals(Letter.G, copy.letter);
		assertEquals(2, copy.line);
		assertEquals("g2", copy.files());
		assertEquals(Copies.byLabel("F2"), Copies.above(copy));
		assertEquals(4, copy.ores().size(), "four ores");
		assertEquals(2, copy.locals().size(), "two creatures of its own");
		assertNotNull(copy.hunter(), "and a hunter");
		assertEquals(3, copy.sites().size(), "three structures people find");
		assertEquals("valhalla_fighting_yard", copy.bossPlace());
		assertEquals(4, copy.biomes().size());
	}

	@Test
	void itsGearAndThingsAreRegistered() {
		for (String id : new String[] {"valhalla_oathblade", "valhalla_seax", "valhalla_bearded_axe", "valhalla_boar_spear", "valhalla_galdr_staff",
			"valhalla_thrall_pick", "valhalla_felling_axe", "valhalla_turf_spade", "valhalla_reaping_hook", "valhalla_fjord_line",
			"valhalla_raven_feather", "valhalla_shield_boss", "valhalla_mead", "valhalla_smoked_boar", "valhalla_pocket_runestone", "valhalla_host_horn",
			"valhalla_wolfmail_helmet", "valhalla_wolfmail_chestplate", "valhalla_wolfmail_leggings", "valhalla_wolfmail_boots"}) {
			assertTrue(CustomItems.exists(id), id);
		}
	}

	@Test
	void theKeeperHasAFileWithAtLeastFiveMoves() {
		BossFile file = BossFiles.get(BossFiles.copyId("g2"));
		assertNotNull(file);
		assertEquals("The Thrice Fallen", file.folk());
		assertTrue(file.lines().size() >= 5, "five moves");
	}

	@Test
	void everyBiomeAndStructureFileIsThere() {
		for (String biome : g2().biomes()) {
			assertTrue(Files.exists(Path.of("src/main/resources/data/civilcraft/worldgen/biome/copies/g2/" + biome + ".json")), biome);
		}
		for (String spec : new String[] {"valhalla_rune_ring", "valhalla_ship_grave", "valhalla_meadsmans_hut", "valhalla_fighting_yard"}) {
			assertTrue(Files.exists(Path.of("structures/" + spec + ".json")), spec);
		}
		assertTrue(Files.exists(Path.of("src/main/resources/data/civilcraft/dimension_type/copies/g2.json")));
	}
}
