package com.civilcraft.fishing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.fishing.Fish.Group;
import com.civilcraft.fishing.Tackle.Rig;
import com.civilcraft.fishing.Tackle.Slot;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import java.util.HashSet;
import java.util.Set;
import org.junit.jupiter.api.Test;

class TackleTest {
	private static Rig rig(int bait, String... ids) {
		Rig rig = new Rig();
		for (String id : ids) {
			rig.parts.put(Tackle.byId(id).slot, id);
		}
		rig.bait = bait;
		return rig;
	}

	@Test
	void everySlotHasPartsAndIdsAreUnique() {
		Set<String> ids = new HashSet<>();
		for (Tackle.Part part : Tackle.all()) {
			assertTrue(ids.add(part.id));
			assertFalse(part.effect().isBlank(), part.id);
		}
		for (Slot slot : Slot.values()) {
			assertTrue(Tackle.all().stream().anyMatch(part -> part.slot == slot), slot.label);
		}
	}

	@Test
	void betterRodsHaveMoreFittings() {
		assertEquals(Set.of(Slot.HOOK, Slot.BAIT), Tackle.slots(0));
		assertTrue(Tackle.slots(1).contains(Slot.FLOAT) && !Tackle.slots(1).contains(Slot.SINKER));
		assertEquals(5, Tackle.slots(2).size());
		assertNotNull(Tackle.refusal(Tackle.byId("lead_sinker"), 1, 99));
		assertNull(Tackle.refusal(Tackle.byId("lead_sinker"), 2, 99));
		assertNotNull(Tackle.refusal(Tackle.byId("gaff_hook"), 3, 5));
	}

	@Test
	void partsBelowTheLevelOrWithoutASlotDoNothing() {
		Rig rig = rig(0, "treble_hook", "lead_sinker");
		assertEquals(0, Tackle.effects(rig, 3, 5, Hour.DAY, Sky.CLEAR).speed());
		assertEquals(15, Tackle.effects(rig, 3, 20, Hour.DAY, Sky.CLEAR).speed());
		assertEquals(0, Tackle.effects(rig, 0, 20, Hour.DAY, Sky.CLEAR).depth());
		assertEquals(3, Tackle.effects(rig, 3, 20, Hour.DAY, Sky.CLEAR).depth());
	}

	@Test
	void floatsFollowTheClock() {
		Rig day = rig(0, "bright_float");
		assertEquals(20, Tackle.effects(day, 2, 10, Hour.DAY, Sky.CLEAR).speed());
		assertEquals(0, Tackle.effects(day, 2, 10, Hour.NIGHT, Sky.CLEAR).speed());
		assertEquals(25, Tackle.effects(rig(0, "glow_float"), 2, 10, Hour.NIGHT, Sky.CLEAR).speed());
		assertEquals(30, Tackle.effects(rig(0, "quill_float"), 2, 10, Hour.DAY, Sky.RAIN).speed());
		assertEquals(0, Tackle.effects(rig(0, "quill_float"), 2, 10, Hour.DAY, Sky.CLEAR).speed());
	}

	@Test
	void baitOnlyCountsWhileThereIsSome() {
		assertEquals(1, Tackle.effects(rig(0, "cut_bait"), 0, 10, Hour.DAY, Sky.CLEAR).groups().getOrDefault(Group.HUNTER, 1.0));
		assertEquals(1.8, Tackle.effects(rig(5, "cut_bait"), 0, 10, Hour.DAY, Sky.CLEAR).groups().get(Group.HUNTER));
	}

	@Test
	void baitDrawsTheRightFish() {
		Tackle.Effects cut = Tackle.effects(rig(5, "cut_bait"), 0, 10, Hour.DAY, Sky.CLEAR);
		assertTrue(cut.bias(FishCatalog.byId("pike")) > cut.bias(FishCatalog.byId("carp")));
		Tackle.Effects both = Tackle.effects(rig(5, "flat_sinker", "crab_paste"), 3, 20, Hour.DAY, Sky.CLEAR);
		assertEquals(1.6 * 2.2, both.groups().get(Group.SHELL), 1e-9);
	}

	@Test
	void stackingIsCapped() {
		Rig full = rig(10, "treble_hook", "fine_line", "bright_float", "chum", "braided_line", "gaff_hook");
		Tackle.Effects all = Tackle.effects(full, 3, 99, Hour.DAY, Sky.CLEAR);
		assertTrue(all.speed() <= Tackle.MAX_SPEED);
		assertTrue(all.size() <= Tackle.MAX_SIZE);
		assertTrue(all.rare() <= Tackle.MAX_RARE);
		Rig stacked = rig(10, "cord_line", "gaff_hook");
		assertTrue(Tackle.effects(stacked, 3, 99, Hour.DAY, Sky.CLEAR).creature() <= Tackle.MAX_CREATURE);
	}

	@Test
	void rareBoostOnlyTouchesRareFish() {
		Tackle.Effects chum = Tackle.effects(rig(3, "chum"), 0, 10, Hour.DAY, Sky.CLEAR);
		assertEquals(1, chum.bias(FishCatalog.byId("perch")));
		assertEquals(1.2, chum.bias(FishCatalog.byId("pike")), 1e-9);
	}
}
