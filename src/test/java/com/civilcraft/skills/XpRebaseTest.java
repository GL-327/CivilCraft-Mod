package com.civilcraft.skills;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

class XpRebaseTest {
	@BeforeAll
	static void bootstrap() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	@Test
	void levelsBeforeAndAfterForSampleXp() {
		SkillData data = new SkillData();
		data.xp.put("mining", SkillMath.total(30));
		data.xp.put("farming", SkillMath.total(10));
		data.xp.put("combat", 100.0);
		XpRebase.Outcome outcome = XpRebase.apply(data, -1);
		int mining = Skill.MINING.ordinal();
		assertEquals(30, outcome.oldLevels()[mining]);
		assertEquals(SkillMath.levelFor(SkillMath.total(30) * XpRebase.FACTOR), outcome.newLevels()[mining]);
		assertEquals(SkillMath.total(30) * XpRebase.FACTOR, data.own(Skill.MINING), 1e-9);
		assertEquals(10, outcome.oldLevels()[Skill.FARMING.ordinal()]);
		assertEquals(SkillMath.levelFor(SkillMath.total(10) * XpRebase.FACTOR), outcome.newLevels()[Skill.FARMING.ordinal()]);
		assertEquals(1, outcome.oldLevels()[Skill.COMBAT.ordinal()]);
		assertEquals(1, outcome.newLevels()[Skill.COMBAT.ordinal()]);
		assertEquals(100 * XpRebase.FACTOR, data.xp.get("combat"), 1e-9);
		assertTrue(outcome.newLevels()[mining] < 30);
	}

	@Test
	void everySkillLevelAndFileLevelLostIsPaid() {
		SkillData data = new SkillData();
		data.xp.put("mining", SkillMath.total(30));
		data.xp.put("farming", SkillMath.total(10));
		int mining = SkillMath.levelFor(SkillMath.total(30) * XpRebase.FACTOR);
		int farming = SkillMath.levelFor(SkillMath.total(10) * XpRebase.FACTOR);
		int lost = (30 - mining) + (10 - farming);
		XpRebase.Outcome outcome = XpRebase.apply(data, 100);
		assertEquals(lost, outcome.skillLevelsLost());
		assertEquals(11, outcome.oldFileLevel());
		assertEquals(100 - lost, outcome.newFilePoints());
		int newFileLevel = 1 + (100 - lost) / 10;
		assertEquals(newFileLevel, outcome.newFileLevel());
		assertEquals(11 - newFileLevel, outcome.fileLevelsLost());
		assertEquals((lost + 11L - newFileLevel) * 2_500, outcome.coins());
	}

	@Test
	void aProfileWithNoXpLosesAndIsOwedNothing() {
		XpRebase.Outcome outcome = XpRebase.apply(new SkillData(), -1);
		assertEquals(0, outcome.skillLevelsLost());
		assertEquals(0, outcome.fileLevelsLost());
		assertEquals(0, outcome.coins());
	}

	@Test
	void theMarkerIsSetSoTheRebaseCanBeToldNotToRunAgain() {
		SkillData data = new SkillData();
		assertFalse(data.rebases.contains(XpRebase.ID));
		XpRebase.apply(data, -1);
		assertTrue(data.rebases.contains(XpRebase.ID));
	}

	@Test
	void perksAboveTheNewLevelAreReleased() {
		SkillData data = new SkillData();
		data.xp.put("mining", SkillMath.total(30));
		int after = SkillMath.levelFor(SkillMath.total(30) * XpRebase.FACTOR);
		data.perks.put("mining:5", "a");
		data.perks.put("mining:" + (after / 5 * 5), "b");
		data.perks.put("mining:" + (after / 5 * 5 + 5), "c");
		data.perks.put("mining:30", "d");
		data.xp.put("farming", SkillMath.total(10));
		data.perks.put("farming:5", "e");
		XpRebase.apply(data, -1);
		assertEquals("a", data.perks.get("mining:5"));
		assertEquals("b", data.perks.get("mining:" + (after / 5 * 5)));
		assertNull(data.perks.get("mining:" + (after / 5 * 5 + 5)));
		assertNull(data.perks.get("mining:30"));
		assertEquals("e", data.perks.get("farming:5"), "a skill that kept its level keeps its pick");
	}

	@Test
	void levelsAlreadyPaidStayPaid() {
		SkillData data = new SkillData();
		data.xp.put("mining", SkillMath.total(30));
		data.rewarded.put("mining", 12);
		data.xp.put("farming", SkillMath.total(20));
		XpRebase.apply(data, -1);
		assertEquals(30, data.rewarded.get("mining"));
		assertEquals(20, data.rewarded.get("farming"));
	}

	@Test
	void theNoticeNamesWhatWasLostAndPaid() {
		SkillData data = new SkillData();
		data.xp.put("mining", SkillMath.total(30));
		XpRebase.Outcome outcome = XpRebase.apply(data, 40);
		String text = XpRebase.notice(outcome, outcome.coins());
		assertTrue(text.contains("You lost " + outcome.skillLevelsLost() + " skill levels"));
		assertTrue(text.contains("coins"));
	}

	@Test
	void aFullPurseGetsWhatFitsAndTheRestStaysOwed() {
		assertEquals(500, XpRebase.payable(500, 1_000));
		assertEquals(300, XpRebase.payable(500, 300));
		assertEquals(0, XpRebase.payable(500, 0));
	}

	@Test
	void somebodyNewHasNothingToCut() {
		SkillData data = new SkillData();
		assertFalse(XpRebase.hasXp(data));
		data.xp.put(Skill.MINING.id, 0.0);
		assertFalse(XpRebase.hasXp(data));
		data.xp.put(Skill.MINING.id, 40.0);
		assertTrue(XpRebase.hasXp(data));
	}
}
