package com.civilcraft.slayer;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import org.junit.jupiter.api.Test;

class TierPickTest {
	@Test
	void aTierCanBePickedAnywhereWhenNothingBlocksIt() {
		assertNull(TierMenu.refusal(null, false));
	}

	@Test
	void aDenialComesBeforeAnOpenContract() {
		assertEquals("Needs level 3.", TierMenu.refusal("Needs level 3", true));
	}

	@Test
	void anOpenContractBlocksAnotherPick() {
		assertEquals("You already hold a contract.", TierMenu.refusal(null, true));
	}
}
