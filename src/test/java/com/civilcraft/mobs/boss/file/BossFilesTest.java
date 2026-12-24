package com.civilcraft.mobs.boss.file;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.fishing.Creature;
import com.civilcraft.fishing.SeaCreatures;
import com.civilcraft.world.boss.WorldBosses;
import com.civilcraft.world.copies.AllCopies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.hunt.Quarry;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** Every boss in the mod has a file, and every file is short and reads in the records' voice. */
class BossFilesTest {
	private static final Pattern OXFORD = Pattern.compile(",[^,.]*,\\s+(and|or)\\s");
	private static final Pattern CONTRAST = Pattern.compile("(?i)it.s not|not just");

	@BeforeAll
	static void bootstrap() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	static void need(List<String> missing, String id) {
		if (BossFiles.get(id) == null) {
			missing.add(id);
		}
	}

	@Test
	void everyWorldBossAndHuntHasAFile() {
		List<String> missing = new ArrayList<>();
		WorldBosses.ALL.forEach(def -> need(missing, def.id()));
		Quarry.ALL.forEach(def -> need(missing, def.id()));
		for (String id : List.of("the_understudy", "barrow_brute", "ender_dragon", "end_voidwright")) {
			need(missing, id);
		}
		assertTrue(missing.isEmpty(), "no boss file for " + missing);
	}

	@Test
	void everySeaCreatureWithASignatureFightHasAFile() {
		List<String> missing = new ArrayList<>();
		for (Creature creature : SeaCreatures.all()) {
			if (creature.signature() != null) {
				need(missing, creature.id());
			}
		}
		assertTrue(missing.isEmpty(), "no boss file for " + missing);
	}

	@Test
	void everyCopyWithAKeeperHasAFile() throws ReflectiveOperationException {
		var method = AllCopies.class.getDeclaredMethod("every");
		method.setAccessible(true);
		List<String> missing = new ArrayList<>();
		int keepers = 0;
		for (Object each : (List<?>) method.invoke(null)) {
			Copy copy = (Copy) each;
			if (!copy.bossPlace().isEmpty()) {
				keepers++;
				need(missing, BossFiles.copyId(copy.files()));
			}
		}
		assertTrue(keepers >= 30, "about thirty copies have a keeper");
		assertTrue(missing.isEmpty(), "no boss file for " + missing);
	}

	@Test
	void filesAreShortAndKeyedByTheirOwnId() {
		assertFalse(BossFiles.all().isEmpty());
		BossFiles.all().forEach((id, file) -> {
			assertEquals(id, file.id());
			assertTrue(file.lines().size() >= BossFile.MIN_LINES && file.lines().size() <= BossFile.MAX_LINES, id);
		});
	}

	@Test
	void textFollowsTheWritingRules() {
		BossFiles.all().forEach((id, file) -> {
			List<String> texts = new ArrayList<>(List.of(file.folk(), file.record()));
			file.lines().forEach(line -> texts.addAll(List.of(line.name(), line.warns(), line.answer())));
			for (String text : texts) {
				assertFalse(OXFORD.matcher(text).find(), id + ": " + text);
				assertFalse(CONTRAST.matcher(text).find(), id + ": " + text);
				assertFalse(text.contains("\u2014") || text.contains("\u2013"), id + ": " + text);
			}
		});
	}

	@Test
	void aFileWithTooFewOrTooManyLinesIsRefused() {
		BossFile.Line one = BossFile.line("A", "b", "c");
		assertThrows(IllegalArgumentException.class, () -> BossFile.of("x", "X", "Y", one, one));
		assertThrows(IllegalArgumentException.class, () -> BossFile.of("x", "X", "Y", one, one, one, one, one, one, one));
		assertNotNull(BossFile.of("x", "X", "Y", one, one, one));
		assertThrows(IllegalArgumentException.class, () -> BossFile.line("A", "b \u2014 c", "d"));
	}

	@Test
	void theReadingIsOverInUnderTwentySeconds() {
		for (BossFile file : BossFiles.all().values()) {
			assertTrue(Briefing.length(file) <= 20 * 20, file.id());
		}
	}
}
