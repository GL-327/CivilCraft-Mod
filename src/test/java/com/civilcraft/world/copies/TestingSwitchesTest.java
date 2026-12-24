package com.civilcraft.world.copies;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.core.config.Config;
import com.civilcraft.items.ItemKind;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The switch that opens every copy to everyone, and the commands that go with it for testing. */
class TestingSwitchesTest {
	private static List<Copy> all;

	@BeforeAll
	static void register() {
		Copies.reset();
		Copies.addAll(AllCopies.every());
		all = Copies.all();
	}

	@Test
	void theSwitchIsOffUntilSomebodyTurnsItOn() {
		assertFalse(new Config().copiesOpenToAll);
	}

	@Test
	void whileItIsOnEveryCopyIsOpenAndWithoutItOnlyWhatWasEarnedIs() {
		Copy top = Copies.byLabel("B1"), below = Copies.byLabel("C1"), last = all.getLast();
		CopyAccess.File record = new CopyAccess.File(Set.of(below.label), Set.of(), letter -> false, false);
		assertFalse(CopyAccess.open(top, record), "the top of a line waits on its research");
		assertTrue(CopyAccess.open(below, record));
		for (Copy copy : all) {
			assertTrue(CopyAccess.open(copy, new CopyAccess.File(Set.of(), Set.of(), letter -> false, true)), copy.label + " is open to all while the switch is on");
		}
		assertFalse(CopyAccess.open(last, record), "switching it off gives back only the record");
	}

	@Test
	void theNextCopyIsTheNextOnTheListAndCopyTwoFromAnywhereElse() {
		Copy two = Copies.byLabel("2");
		assertNotNull(two);
		assertEquals(two, CopiesCommand.after(null, all, two));
		assertEquals(all.get(1), CopiesCommand.after(all.getFirst(), all, two));
		assertNull(CopiesCommand.after(all.getLast(), all, two), "past the last there is nothing");

	}

	@Test
	void aKitIsWhatIsWornHeldOrEatenAndSixteenOfWhatStacks() {
		assertFalse(CopiesCommand.carried(ItemKind.MATERIAL));
		for (ItemKind kind : List.of(ItemKind.SWORD, ItemKind.HELMET, ItemKind.PICKAXE, ItemKind.RELIC, ItemKind.CONSUMABLE)) {
			assertTrue(CopiesCommand.carried(kind), kind + " goes in a kit");
		}
		assertEquals(16, CopiesCommand.kitCount(64));
		assertEquals(1, CopiesCommand.kitCount(1));
	}

	@Test
	void aClosedCopyOrLineIsShutEvenToThoseWhoHaveItAndOpensAgainAsItWas() {
		var config = Config.get();
		var before = config.closedCopies;
		Copy copy = Copies.byLabel("B7");
		Copy other = Copies.byLabel("B6");
		var file = new CopyAccess.File(Set.of("B7", "B6"), Set.of(), letter -> true, false);
		try {
			for (String shut : List.of("B7", "b7 ", "7")) {
				config.closedCopies = List.of(shut);
				assertFalse(CopyAccess.open(copy, file), shut);
				assertEquals(CopyAccess.State.LOCKED, CopyAccess.state(copy, file), shut);
				assertEquals(1, CopyAccess.needs(copy, file).size(), shut);
				assertTrue(CopyAccess.open(other, file), "the line beside it, with " + shut);
			}
			config.closedCopies = List.of();
			assertTrue(CopyAccess.open(copy, file));
		} finally {
			config.closedCopies = before;
		}
	}
}
