package com.civilcraft.licence;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.skills.Perk;
import com.civilcraft.skills.Skill;
import org.junit.jupiter.api.Test;

class LicenceMathTest {
	@Test
	void thereAreTwelveGradesWithRisingMarks() {
		LicenceGrade[] grades = LicenceGrade.values();
		assertEquals(12, grades.length);
		assertEquals(0, grades[0].mark);
		assertEquals(0, grades[0].fee);
		for (int i = 1; i < grades.length; i++) {
			assertTrue(grades[i].mark > grades[i - 1].mark, grades[i].name());
			assertTrue(grades[i].fee >= 0);
		}
	}

	@Test
	void gradesOpenInOrderAndOnlyPastTheirMark() {
		LicenceData data = new LicenceData();
		assertTrue(LicenceMath.canTake(data, LicenceGrade.COMPACTING));
		assertFalse(LicenceMath.canTake(data, LicenceGrade.PACK_DROPS), "not before the one in front");
		data.held = 1;
		assertFalse(LicenceMath.canTake(data, LicenceGrade.PACK_DROPS), "mark not reached");
		data.mined = LicenceGrade.PACK_DROPS.mark;
		assertTrue(LicenceMath.canTake(data, LicenceGrade.PACK_DROPS));
		data.mined = 1_000_000;
		assertFalse(LicenceMath.canTake(data, LicenceGrade.SMELTING), "still in order");
		data.held = LicenceGrade.values().length;
		assertNull(LicenceMath.next(data));
	}

	@Test
	void aGradeIsOnOnlyWhenHeldAndNotSwitchedOff() {
		LicenceData data = new LicenceData();
		assertFalse(data.on(LicenceGrade.PACK_DROPS));
		data.held = 2;
		assertTrue(data.on(LicenceGrade.PACK_DROPS));
		data.flip(LicenceGrade.PACK_DROPS);
		assertFalse(data.on(LicenceGrade.PACK_DROPS));
		data.flip(LicenceGrade.PACK_DROPS);
		assertTrue(data.on(LicenceGrade.PACK_DROPS));
	}

	@Test
	void compactingStartsOffForEveryItem() {
		assertTrue(new LicenceData().compact.isEmpty());
		assertTrue(new LicenceData().leaveBehind.isEmpty());
		assertTrue(LicenceMath.COMPACTABLE.containsKey("cobblestone"));
	}

	@Test
	void compactingKeepsTheRemainderAndCarriesOverAPocketCount() {
		LicenceData data = new LicenceData();
		data.pockets.put("enchanted_cobblestone", 150);
		assertEquals(0, LicenceMath.compact(data, "enchanted_cobblestone", 9));
		assertEquals(159, data.pockets.get("enchanted_cobblestone"));
		assertEquals(1, LicenceMath.compact(data, "enchanted_cobblestone", 2));
		assertEquals(1, data.pockets.get("enchanted_cobblestone"));
		assertEquals(3, LicenceMath.compact(data, "enchanted_cobblestone", 480));
		assertEquals(1, data.pockets.get("enchanted_cobblestone"));
	}

	@Test
	void wideVeinsRaiseTheVeinLimitOnlyWhileOn() {
		LicenceData data = new LicenceData();
		assertEquals(12, LicenceMath.veinLimit(data));
		data.held = 12;
		assertEquals(32, LicenceMath.veinLimit(data));
		data.flip(LicenceGrade.WIDE_VEINS);
		assertEquals(12, LicenceMath.veinLimit(data));
	}

	@Test
	void pebblePocketsIsGoneAndMiningTenStillOffersTwoChoices() {
		assertTrue(Perk.all().stream().noneMatch(perk -> perk.id.equals("pebble_pockets")));
		assertEquals(2, Perk.at(Skill.MINING, 10).size());
	}
}
